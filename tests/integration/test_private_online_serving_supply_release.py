"""Quiescent cleanup of the exact owners from a synthetic serving supply."""

from contextlib import ExitStack
from dataclasses import replace
import builtins
import os
import time

import pytest

from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.private_online_serving_operator_supply import (
    PreparedServingOperatorSupply,
    run_serving_operator_supply,
)
from slaif_raggedized_helper.private_online_serving_supply_release import (
    release_serving_operator_supply,
)

import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    declaration,
    prepared_launch,
    search_owner_world,
    short_titled_product,
)
from test_private_online_serving_supply_journey import _scoped_search


def _unexpected(*args, **kwargs):
    pytest.fail("the quiescent cleanup reached a dormant operation")


@pytest.fixture
def operator_supply(prepared_launch):  # noqa: F811
    fixture = prepared_launch
    return PreparedServingOperatorSupply(
        prepared=fixture.prepared, startup_gateway=fixture.gateway, startup_rerank=fixture.rerank,
        count=2, budget=10_000, count_sequence=_unexpected,
        output_reserve=16, deadline_seconds=20.0, **fixture.holders,
    )


def _startup(supply):
    return supply.prepared.resources.startup_resources.resources


def _acquire_pair(supply, pair):
    roots = supply.prepared.resources.prepared.roots
    return pair.acquire(roots.originals, roots.derived)


def _known_pending(supply, holder):
    holder.reserve()
    pair = stores.ExistingStorePair(time.monotonic() + 15.0)
    holder.attach(pair)
    try:
        _acquire_pair(supply, pair)
        with pair.derived._read_guard, pytest.raises(stores.StorePairError):
            pair.release()
    finally:
        holder.settle()
    assert holder.pair is pair and not holder._reservation.locked()
    assert pair.original._closed and not pair.derived._closed and pair.derived._owner.fds
    return pair


def _retry_if_held(holder):
    if holder.pair is not None:
        holder.retry_release()


def _no_resource_work(monkeypatch, fixture):
    startup = fixture.prepared.resources.startup_resources.resources
    monkeypatch.setattr(stores._StorePairCustody, "reserve", _unexpected)
    monkeypatch.setattr(stores.ExistingStorePair, "acquire", _unexpected)
    monkeypatch.setattr(type(startup.resident), "acquire", _unexpected)
    monkeypatch.setattr(checked.launch.process.pol, "bootstrap_private_listener", _unexpected)
    monkeypatch.setattr(GatewayGenerator, "_transport_instance", _unexpected)
    monkeypatch.setattr(type(fixture.rerank.client), "_socket_exchange", _unexpected)
    monkeypatch.setattr(fixture.rerank.client, "close", _unexpected)
    monkeypatch.setattr(fixture.rerank.client, "cancel", _unexpected)
    monkeypatch.setattr(fixture.world["transport"], "close", _unexpected)
    monkeypatch.setattr(builtins, "open", _unexpected)
    monkeypatch.setattr(os, "open", _unexpected)


@pytest.mark.parametrize("case", ["ready", "pending", "interrupted"])
def test_release_after_actual_serving(operator_supply, prepared_launch, monkeypatch, case):  # noqa: F811
    supply = operator_supply
    state = checked._observe_launch(prepared_launch, monkeypatch, [_scoped_search()], case)
    state.hold_pending = case != "ready"
    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as primary:
            run_serving_operator_supply(supply)
        assert primary.value is state.fault
        checked._assert_cleanup(state, prepared_launch, state.fault)
    else:
        outcome = run_serving_operator_supply(supply)
        checked._assert_cleanup(state, prepared_launch)
        assert (outcome.kind, outcome.reason) == (checked.launch.process.KIND_STOPPED, None)

    startup_pair, search_pair = state.pairs
    startup = _startup(supply)
    assert startup_pair is startup.pair
    checked._assert_pair_closed(startup_pair)
    assert startup.resident.encoder._state == "closed"
    assert len(state.inst["leaf_calls"]) == 1
    holder = supply.search_store_custody
    if case != "ready":
        assert holder.pair is search_pair and not search_pair.derived._closed
        assert search_pair.derived._owner.fds
    state.hold_pending = False
    with monkeypatch.context() as quiescent:
        _no_resource_work(quiescent, prepared_launch)
        assert release_serving_operator_supply(supply) is True
    assert holder.pair is None
    checked._assert_pair_closed(search_pair)

    with monkeypatch.context() as repeat:
        _no_resource_work(repeat, prepared_launch)
        repeat.setattr(stores._StorePairCustody, "retry_release", _unexpected)
        repeat.setattr(stores._OriginalStore, "close", _unexpected)
        repeat.setattr(stores._DerivedStore, "close", _unexpected)
        repeat.setattr(type(startup.resident.encoder), "close", _unexpected)
        repeat.setattr(os, "close", _unexpected)
        assert release_serving_operator_supply(supply) is True
    if case == "interrupted":
        assert primary.value is state.fault


def test_pending_on_each_route_and_startup_survives_multiple_faults(
    operator_supply, monkeypatch, capsys, caplog,
):
    supply = operator_supply
    search = supply.search_store_custody
    answer = supply.answer_store_custody
    span = supply.span_store_custody
    startup = _startup(supply)
    with ExitStack() as cleanup:
        pairs = []
        for holder in (search, answer, span):
            cleanup.callback(_retry_if_held, holder)
            pairs.append(_known_pending(supply, holder))
        search_pair, answer_pair, span_pair = pairs
        cleanup.callback(startup.pair.release)
        _acquire_pair(supply, startup.pair)
        cleanup.callback(startup.resident.release)
        startup.resident.acquire()
        encoder = startup.resident.encoder

        other = stores.ExistingStorePair(time.monotonic() + 15.0)
        cleanup.callback(other.release)
        _acquire_pair(supply, other)
        unrelated_fds = (set(other.original._owner.fds), set(other.derived._owner.fds))

        attempts = []
        real_close_derived = stores._DerivedStore.close

        def close_derived(owner):
            attempts.append(owner)
            return real_close_derived(owner)

        clean_order = [pair.derived for pair in (*pairs, startup.pair)]
        with monkeypatch.context() as faults:
            faults.setattr(stores._DerivedStore, "close", close_derived)
            with (
                search_pair.derived._read_guard, answer_pair.derived._read_guard,
                startup.pair.derived._read_guard, encoder._lock,
            ):
                assert release_serving_operator_supply(supply) is False
                assert attempts == clean_order
                assert search.pair is search_pair and search_pair.derived._owner.fds
                assert answer.pair is answer_pair and answer_pair.derived._owner.fds
                assert span.pair is None
                checked._assert_pair_closed(span_pair)
                assert startup.pair.original._closed and not startup.pair.derived._closed
                assert startup.pair.derived._owner.fds
                assert startup.resident.encoder is encoder and encoder._state == "open"

            attempts.clear()
            assert release_serving_operator_supply(supply) is True
            assert attempts == [*clean_order[:2], startup.pair.derived]
        assert all(holder.pair is None for holder in (search, answer, span))
        for pair in pairs:
            checked._assert_pair_closed(pair)
        checked._assert_pair_closed(startup.pair)
        assert startup.resident.encoder is encoder and encoder._state == "closed"
        assert not other.original._closed and not other.derived._closed
        assert (other.original._owner.fds, other.derived._owner.fds) == unrelated_fds
    assert capsys.readouterr() == ("", "")
    assert not caplog.records


@pytest.mark.parametrize("where", ["span", "startup"])
def test_uncertain_close_preserves_the_original_latch(operator_supply, monkeypatch, where):
    supply = operator_supply
    holder = supply.span_store_custody
    if where == "span":
        pair = _known_pending(supply, holder)
    else:
        pair = _acquire_pair(supply, _startup(supply).pair)
    held = set(pair.derived._owner.fds)
    first = min(held)
    attempted = []
    real_close = os.close

    def close_then_fault(fd):
        if fd in held:
            attempted.append(fd)
        real_close(fd)
        if fd == first:
            raise OSError("synthetic close outcome unavailable")

    with monkeypatch.context() as fault:
        fault.setattr(os, "close", close_then_fault)
        assert release_serving_operator_supply(supply) is False
    assert set(attempted) == held and len(attempted) == len(held)
    assert pair.original._closed and pair.derived._closed
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == {first}
    with monkeypatch.context() as repeat:
        repeat.setattr(os, "close", _unexpected)
        assert release_serving_operator_supply(supply) is False
    assert pair.derived._owner.unknown == {first}
    assert (holder.pair if where == "span" else _startup(supply).pair) is pair


def test_first_cleanup_interruption_keeps_identity_after_all_attempts(
    operator_supply, monkeypatch,
):
    supply = operator_supply
    startup = _startup(supply)
    search = supply.search_store_custody
    answer = supply.answer_store_custody
    span = supply.span_store_custody
    with ExitStack() as cleanup:
        pending = {}
        for holder in (search, answer, span):
            cleanup.callback(_retry_if_held, holder)
            pending[holder] = _known_pending(supply, holder)
        cleanup.callback(startup.pair.release)
        _acquire_pair(supply, startup.pair)
        cleanup.callback(startup.resident.release)
        startup.resident.acquire()

        first = KeyboardInterrupt("bounded first cleanup interruption")
        second = SystemExit("bounded second cleanup interruption")
        faults = {
            pending[search].derived: OSError("bounded ordinary cleanup error"),
            pending[answer].derived: first,
            pending[span].derived: second,
        }
        attempts = []
        real_close = stores._DerivedStore.close

        def close(owner):
            attempts.append(owner)
            if owner in faults:
                raise faults[owner]
            return real_close(owner)

        with monkeypatch.context() as fault:
            fault.setattr(stores._DerivedStore, "close", close)
            with pytest.raises(KeyboardInterrupt) as caught:
                release_serving_operator_supply(supply)

        assert caught.value is first
        assert attempts == [*faults, startup.pair.derived]
        assert all(holder.pair is pair for holder, pair in pending.items())
        assert all(not holder._reservation.locked() for holder in pending)
        for pair in pending.values():
            assert not pair.derived._closed and pair.derived._owner.fds
        checked._assert_pair_closed(startup.pair)
        assert startup.resident.encoder._state == "closed"
        assert release_serving_operator_supply(supply) is True


def test_malformed_outer_values_refuse_before_any_release(operator_supply, monkeypatch):
    supply = operator_supply
    startup = _startup(supply)
    with ExitStack() as cleanup:
        cleanup.callback(_retry_if_held, supply.search_store_custody)
        pending = _known_pending(supply, supply.search_store_custody)

        class ForeignSupply(PreparedServingOperatorSupply):
            pass

        class Unreadable:
            def __getattribute__(self, _):
                _unexpected()

        resources = supply.prepared.resources
        views = resources.startup_resources
        values = (
            None, checked._fixed_setup(), Unreadable(), object.__new__(ForeignSupply),
            object.__new__(PreparedServingOperatorSupply),
            replace(supply, prepared=Unreadable()),
            replace(supply, prepared=replace(supply.prepared, resources=Unreadable())),
            replace(supply, answer_store_custody=stores.SearchStoreCustody()),
            replace(supply, span_store_custody=object.__new__(stores.RetainedSpanStoreCustody)),
            replace(supply, prepared=replace(supply.prepared, resources=replace(
                resources, startup_resources=replace(views, resources=replace(startup, pair=None)),
            ))),
        )
        with monkeypatch.context() as refused:
            refused.setattr(stores._StorePairCustody, "retry_release", _unexpected)
            refused.setattr(stores.ExistingStorePair, "release", _unexpected)
            refused.setattr(type(startup.resident), "release", _unexpected)
            for value in values:
                assert release_serving_operator_supply(value) is False
        assert supply.search_store_custody.pair is pending


def test_reserved_empty_slot_refuses_while_other_pending_owner_cleans(operator_supply):
    supply = operator_supply
    empty = supply.search_store_custody
    other = supply.answer_store_custody
    with ExitStack() as cleanup:
        cleanup.callback(_retry_if_held, other)
        pending = _known_pending(supply, other)
        empty.reserve()
        try:
            assert empty.pair is None and empty._reservation.locked()
            assert release_serving_operator_supply(supply) is False
            assert empty.pair is None and empty._reservation.locked()
            assert other.pair is None and not other._reservation.locked()
            checked._assert_pair_closed(pending)
        finally:
            empty.settle()

    assert empty.pair is None and not empty._reservation.locked()
    assert release_serving_operator_supply(supply) is True
    assert release_serving_operator_supply(supply) is True
