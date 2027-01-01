"""Bounded serving lifetime evidence with the original synthetic owners."""

import signal
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_operator_supply as operator
from slaif_raggedized_helper import private_online_serving_process as process
from slaif_raggedized_helper import private_online_serving_supply_lifetime as lifetime
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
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

Outcome = lifetime.ServingSupplyLifetimeOutcome
_MARKER = "synthetic non-authoritative lifetime detail"


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded lifetime test reached a dormant operation")


@pytest.fixture
def prepared_supply(prepared_launch, tmp_path, monkeypatch):  # noqa: F811
    fixture = prepared_launch
    application = fixture.prepared.resources.prepared
    # The checked launch fixture uses an invalid post-preparation file as a
    # control. Its admitted configuration supplies this preparation's file.
    Path(fixture.files[1]).write_text(application.config.model_dump_json(), encoding="utf-8")
    batch = tmp_path / "batch-input" / "approved-job-batch.json"
    current = fixture.gateway.current
    rerank = fixture.rerank
    gateway_count = checked.gateway_budget.GatewayTextCountDeclaration(
        current.observation.route_identity, current.runtime_scope, "synthetic-tokenizer",
        "synthetic-template", 512, 16_384, _unexpected,
    )
    attachment = operator.RerankAttachmentInputs(
        str(tmp_path / "private"), 15.0, rerank.manifest, rerank.worker, rerank.serving_scope,
        rerank.gate_evidence, rerank.definition, rerank.runtime, rerank.limit,
    )
    monkeypatch.setattr(GatewayGenerator, "_transport_instance", _unexpected)
    supply = operator.prepare_serving_operator_supply(
        *fixture.files, str(batch), checked.batch_fixture._expected(batch.read_bytes()),
        startup_end=application.startup_end, **checked._AUTHORITY,
        gateway_current=current, gateway_count=gateway_count, rerank=attachment,
        count=2, budget=10_000, count_sequence=_unexpected, output_reserve=16,
        deadline_seconds=20.0,
    )
    assert type(supply) is operator.PreparedServingOperatorSupply
    fixture.cleanup.callback(supply.startup_rerank.client.close)
    return supply, SimpleNamespace(
        prepared=supply.prepared, gateway=supply.startup_gateway, rerank=supply.startup_rerank,
        fx=fixture.fx, world=fixture.world, cleanup=fixture.cleanup,
        holders={name: getattr(supply, name) for name in fixture.holders},
    )


@pytest.mark.parametrize("case", ["ready", "pending", "interrupted"])
def test_checked_supply_runs_then_releases_its_original_owners(prepared_supply, monkeypatch, case):
    supply, fixture = prepared_supply
    state = checked._observe_launch(fixture, monkeypatch, [_scoped_search()], case)
    state.hold_pending = case != "ready"
    calls = []
    settlement = []

    def run(original):
        calls.append(("run", original))
        try:
            return operator.run_serving_operator_supply(original)
        finally:
            calls.append(("unwound", original))

    def release(original):
        calls.append(("release", original))
        quiescent = (
            all(listener.fileno() == -1 for listener in state.inst["listeners"])
            and all(stream.fileno() == -1 for stream, _, _ in state.accepted)
            and all(signal.getsignal(number) is prior for number, prior in zip(
                checked._SIGNALS, state.dispositions, strict=True,
            ))
        )
        confirmed = release_serving_operator_supply(original)
        settlement.append((quiescent, confirmed))
        return confirmed

    monkeypatch.setattr(lifetime, "run_serving_operator_supply", run)
    monkeypatch.setattr(lifetime, "release_serving_operator_supply", release)
    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            lifetime.run_and_release_serving_supply(supply)
        assert caught.value is state.fault
        checked._assert_cleanup(state, fixture, state.fault)
        assert checked.entry_fixture._read_all(state.inst["peers"][0]) == b""
    else:
        expected = Outcome.CLEAN_STOP if case == "ready" else Outcome.CLEANUP_UNCONFIRMED
        assert lifetime.run_and_release_serving_supply(supply) is expected
        checked._assert_cleanup(state, fixture)
        assert len(state.stop_checks) == 1
        assert (state.entry_result.kind, state.entry_result.reason) == (process.KIND_STOPPED, None)

    assert [operation for operation, _ in calls] == ["run", "unwound", "release"]
    assert all(original is supply for _, original in calls)
    assert settlement == [(True, case == "ready")]
    assert len(state.inst["leaf_calls"]) == 1
    startup = supply.prepared.resources.startup_resources.resources
    startup_pair, search_pair = state.pairs
    assert startup_pair is startup.pair
    checked._assert_pair_closed(startup_pair)
    assert startup.resident.encoder._state == "closed"
    holder = supply.search_store_custody
    assert not holder._reservation.locked()
    if case != "ready":
        assert holder.pair is search_pair and search_pair.end is state.accepted[0][2]
        assert search_pair.original._closed and not search_pair.derived._closed
        assert search_pair.derived._owner.fds
        state.hold_pending = False
        assert release_serving_operator_supply(supply) is True
    assert holder.pair is None
    checked._assert_pair_closed(search_pair)


def test_checked_process_refusal_still_releases_supply(prepared_supply, monkeypatch):
    supply, fixture = prepared_supply
    state = checked._observe_launch(fixture, monkeypatch, [])
    attempts = []
    confirmed = []

    def refused_bootstrap(*args):
        attempts.append(args)
        raise process.pol.ListenerBootstrapError()

    def release(original):
        assert original is supply
        confirmed.append(release_serving_operator_supply(original))
        return confirmed[-1]

    monkeypatch.setattr(process.pol, "bootstrap_private_listener", refused_bootstrap)
    monkeypatch.setattr(lifetime, "release_serving_operator_supply", release)
    assert lifetime.run_and_release_serving_supply(supply) is Outcome.REFUSED
    assert state.entry_result == process.PrivateServingProcessOutcome(
        process.KIND_REFUSED, process.REASON_STARTUP,
    )
    assert len(attempts) == 1 and confirmed == [True]
    assert not state.accepted and not state.closes
    startup = supply.prepared.resources.startup_resources.resources
    assert state.pairs == [startup.pair]
    checked._assert_pair_closed(startup.pair)
    assert startup.resident.encoder._state == "closed"


class _Unreadable:
    __getattr__ = __repr__ = __bool__ = _unexpected


class _ForeignSupply(operator.PreparedServingOperatorSupply):
    pass


class _ForeignProcessOutcome(process.PrivateServingProcessOutcome):
    pass


class _ForeignKind(str):
    __eq__ = _unexpected


@pytest.fixture
def dispatch_supply():
    # The dispatch tests replace both operations and inspect only outer identity.
    return operator.PreparedServingOperatorSupply(
        prepared=None, startup_gateway=None, startup_rerank=None, **checked._holders(),
        count=2, budget=10_000, count_sequence=_unexpected, output_reserve=16,
        deadline_seconds=20.0,
    )


@pytest.mark.parametrize("value", [
    checked._fixed_setup(), None, {"prepared": None}, _Unreadable(),
    object.__new__(_ForeignSupply), object.__new__(checked.entry.PrivateServingEntryOutcome),
], ids=["preparation-refusal", "absent", "mapping", "foreign", "subclass", "partial-refusal"])
def test_outer_refusal_does_not_dispatch(value, monkeypatch, capsys, caplog):
    monkeypatch.setattr(lifetime, "run_serving_operator_supply", _unexpected)
    monkeypatch.setattr(lifetime, "release_serving_operator_supply", _unexpected)
    assert lifetime.run_and_release_serving_supply(value) is Outcome.REFUSED
    assert capsys.readouterr() == ("", "")
    assert not caplog.records


def _process_outcome(kind, reason):
    outcome = object.__new__(process.PrivateServingProcessOutcome)
    object.__setattr__(outcome, "kind", kind)
    object.__setattr__(outcome, "reason", reason)
    return outcome


def _observe_dispatch(monkeypatch, supply, run_result, release_result):
    calls = []

    def operation(name, original, result):
        calls.append((name, original))
        if isinstance(result, BaseException):
            raise result
        return result

    monkeypatch.setattr(
        lifetime, "run_serving_operator_supply",
        lambda original: operation("run", original, run_result),
    )
    monkeypatch.setattr(
        lifetime, "release_serving_operator_supply",
        lambda original: operation("release", original, release_result),
    )
    return calls


def _assert_dispatch(calls, supply):
    assert [name for name, _ in calls] == ["run", "release"]
    assert all(original is supply for _, original in calls)


@pytest.mark.parametrize(("run_result", "release_result", "expected"), [
    pytest.param(
        process.PrivateServingProcessOutcome(process.KIND_STOPPED, None),
        True, Outcome.CLEAN_STOP, id="clean-stop",
    ),
    pytest.param(checked._fixed_setup(), True, Outcome.REFUSED, id="entry-refusal"),
    pytest.param(
        process.PrivateServingProcessOutcome(process.KIND_REFUSED, process.REASON_RUNTIME),
        True, Outcome.REFUSED, id="process-refusal",
    ),
    pytest.param(OSError(_MARKER), True, Outcome.REFUSED, id="ordinary-run-fault"),
    pytest.param(None, True, Outcome.REFUSED, id="absent-outcome"),
    pytest.param(_Unreadable(), True, Outcome.REFUSED, id="foreign-outcome"),
    pytest.param(
        _ForeignProcessOutcome(process.KIND_STOPPED, None), True, Outcome.REFUSED, id="subclass",
    ),
    pytest.param(
        object.__new__(process.PrivateServingProcessOutcome), True, Outcome.REFUSED, id="partial",
    ),
    pytest.param(
        _process_outcome(_ForeignKind(process.KIND_STOPPED), None),
        True, Outcome.REFUSED, id="wrong-kind-type",
    ),
    pytest.param(_process_outcome(_MARKER, None), True, Outcome.REFUSED, id="unknown-kind"),
    pytest.param(
        _process_outcome(process.KIND_STOPPED, _MARKER), True, Outcome.REFUSED, id="invalid-reason",
    ),
    pytest.param(
        process.PrivateServingProcessOutcome(process.KIND_STOPPED, None),
        1, Outcome.CLEANUP_UNCONFIRMED, id="integer-release",
    ),
    pytest.param(checked._fixed_setup(), False, Outcome.CLEANUP_UNCONFIRMED, id="release-refusal"),
    pytest.param(
        checked._fixed_setup(), _Unreadable(), Outcome.CLEANUP_UNCONFIRMED, id="foreign-release",
    ),
    pytest.param(
        checked._fixed_setup(), OSError(_MARKER), Outcome.CLEANUP_UNCONFIRMED,
        id="ordinary-cleanup-fault",
    ),
])
def test_fixed_result_after_one_dispatch(
    dispatch_supply, run_result, release_result, expected, monkeypatch, capsys, caplog,
):
    calls = _observe_dispatch(monkeypatch, dispatch_supply, run_result, release_result)
    result = lifetime.run_and_release_serving_supply(dispatch_supply)
    assert result is expected
    assert _MARKER not in repr(result)
    _assert_dispatch(calls, dispatch_supply)
    assert capsys.readouterr() == ("", "")
    assert not caplog.records


@pytest.mark.parametrize(("serving_fault", "cleanup_fault"), [
    (KeyboardInterrupt, None),
    (KeyboardInterrupt, OSError),
    (KeyboardInterrupt, SystemExit),
    (None, SystemExit),
    (OSError, SystemExit),
], ids=["run-only", "run-over-ordinary", "run-over-interruption",
        "cleanup-only", "cleanup-over-ordinary"])
def test_interruption_preserves_identity_after_release(
    dispatch_supply, serving_fault, cleanup_fault, monkeypatch, capsys, caplog,
):
    run_result = serving_fault(_MARKER) if serving_fault else checked._fixed_setup()
    release_result = cleanup_fault(_MARKER) if cleanup_fault else True
    expected = run_result if serving_fault is KeyboardInterrupt else release_result
    calls = _observe_dispatch(monkeypatch, dispatch_supply, run_result, release_result)
    with pytest.raises(type(expected)) as caught:
        lifetime.run_and_release_serving_supply(dispatch_supply)
    assert caught.value is expected
    _assert_dispatch(calls, dispatch_supply)
    trace = caught.value.__traceback__
    while trace is not None and trace.tb_frame.f_code.co_name != "run_and_release_serving_supply":
        trace = trace.tb_next
    assert trace is not None
    assert trace.tb_frame.f_locals["supply"] is trace.tb_frame.f_locals["outcome"] is None
    assert capsys.readouterr() == ("", "")
    assert not caplog.records
