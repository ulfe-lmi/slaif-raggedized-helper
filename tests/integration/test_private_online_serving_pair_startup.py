"""Synthetic pair readiness at the checked serving owner's startup boundary."""

import json
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input, native_tokenizers
from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper import rerank_pair_admission as pairs

import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    search_owner_world, short_titled_product,
)
from test_private_online_serving_plan import _wire, _write
from test_private_online_serving_plan_journey import journey  # noqa: F401
from test_private_online_serving_plan_run import _dormant, _holders, _inputs
from test_private_online_serving_plan_supply import (  # noqa: F401
    app_data, approved_supply, checked_supply, declaration, dual, lease_world,
)

Outcome = plan_run.ServingSupplyLifetimeOutcome


@pytest.mark.parametrize("runtime", ["absent", "valid", "late"])
def test_checked_owner_requires_native_pair_readiness(
    journey, monkeypatch, tmp_path, runtime,  # noqa: F811
):
    owner = plan_run.ServingPlanRunOwner()
    pin = journey.pin
    missing_root = tmp_path / "absent-api-pair-runtime"
    if runtime == "absent":
        rerank_path = Path(journey.row["rerank"]["path"])
        declaration = json.loads(rerank_path.read_bytes())
        declaration["runtime"]["root"] = str(missing_root)
        reference = {"path": str(rerank_path), "sha256": _write(rerank_path, _wire(declaration))}
        pin = _write(Path(journey.path), _wire({**journey.row, "rerank": reference}))

    prepare = plan_run.plan_supply.prepare_approved_serving_supply
    admit = pairs.admit_pairs
    run = plan_run.lifetime.run_serving_operator_supply
    release = plan_run.supply_release.release_serving_operator_supply
    prepared, receipts, refused, launches, releases = [], [], [], [], []
    end = time.monotonic() + 28.0
    inputs = _inputs(journey, end, _dormant)

    def observe_prepare(*args, **kwargs):
        assert kwargs["startup_end"] is end
        supply = prepare(*args, **kwargs)
        assert type(supply) is plan_run.PreparedServingOperatorSupply
        assert owner.pending_supply is None
        assert supply.prepared.inventory.end is end
        prepared.append(supply)
        if runtime == "absent":
            assert supply.startup_rerank.runtime.root == missing_root
            assert not missing_root.exists()
        return supply

    def observe_admit(definition, runtime_input, limit, batch, *, operation_end):
        supply, = prepared
        assert owner.pending_supply is supply
        rerank = supply.startup_rerank
        assert definition is rerank.definition and runtime_input is rerank.runtime
        assert limit is rerank.limit and operation_end is end
        assert type(batch) is tuple and len(batch) == 1
        assert len(batch[0]) == 3 and all(0 < len(field) <= 24 for field in batch[0])
        assert not (launches or releases or receipts or refused)
        try:
            admitted = admit(definition, runtime_input, limit, batch, operation_end=end)
        except native_tokenizers.TokenizerError as error:
            refused.append(error)
            raise
        pair, = admitted
        assert (pair.pair_id, pair.query, pair.passage) == batch[0]
        assert type(pair.count) is native_tokenizers.Count
        assert 0 < pair.count.count <= limit
        assert pair.count.artifact_sha256 == definition.sha256
        assert pair.count.backend_version == definition.backend_version
        assert pair.count.role == "reranker_pair" and pair.count.mode == "pair"
        receipts.append(pair.count)
        if runtime == "late":
            # The clock observation at delivery reaches the original end.
            monkeypatch.setattr(
                context_command_input, "time", SimpleNamespace(monotonic=lambda: end),
            )
        return admitted

    def observe_run(supply):
        assert supply is owner.pending_supply is prepared[0]
        launch = SimpleNamespace(
            prepared=supply.prepared, gateway=supply.startup_gateway,
            rerank=supply.startup_rerank, holders=_holders(supply),
            world=journey.world, fx=journey.fx, cleanup=journey.cleanup,
        )
        state = checked._observe_launch(launch, monkeypatch, checked._status_requests()[:1])
        launches.append(state)
        return run(supply)

    def observe_release(supply):
        assert supply is owner.pending_supply is prepared[0]
        releases.append(supply)
        return release(supply)

    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply", observe_prepare)
    monkeypatch.setattr(pairs, "admit_pairs", observe_admit)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_run)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", observe_release)
    monkeypatch.setattr(plan_run.supply_release, "release_serving_operator_supply", observe_release)

    result = owner.run(journey.path, pin, **inputs)
    listeners = [listener for state in launches for listener in state.inst["listeners"]]
    if runtime == "absent":
        assert (result, len(listeners), len(refused)) == (Outcome.REFUSED, 0, 1)
        assert not (launches or receipts)
    elif runtime == "late":
        assert result is Outcome.REFUSED and len(receipts) == 1
        assert not (launches or listeners or refused)
    else:
        assert result is Outcome.CLEAN_STOP
        assert len(receipts) == len(launches) == len(listeners) == 1
        assert not refused and listeners[0].fileno() == -1
        assert launches[0].inst["leaf_calls"] == []
    assert len(prepared) == 1 and releases == prepared
    assert owner.pending_supply is None and owner.reconcile() is True
    assert owner.run(journey.path, pin, **inputs) is Outcome.REFUSED
    assert releases == prepared


@pytest.mark.parametrize("case", [
    "ordinary", "incomplete", "unconfirmed", "interrupted", "release-interrupted",
])
def test_pair_boundary_settles_without_launch(
    approved_supply, monkeypatch, case,  # noqa: F811
):
    fixture = approved_supply
    owner = plan_run.ServingPlanRunOwner()
    release = plan_run.supply_release.release_serving_operator_supply
    fault = KeyboardInterrupt("bounded startup interruption")
    pending = case in ("unconfirmed", "interrupted", "release-interrupted")
    inputs = (str(fixture.path), fixture.pin)
    calls, releases = [], []

    def observe_admit(definition, runtime, limit, batch, *, operation_end):
        calls.append((owner.pending_supply, definition, runtime, limit, operation_end))
        calls.append((owner.run(*inputs, **fixture.arguments), owner.reconcile()))
        if case == "interrupted":
            raise fault
        if case == "incomplete":
            return ()
        raise OSError("synthetic non-authoritative admission marker")

    def observe_release(supply):
        releases.append((supply, owner.pending_supply))
        if len(releases) == 1:
            if case == "unconfirmed":
                return False
            if case == "release-interrupted":
                raise fault
        return release(supply)

    monkeypatch.setattr(pairs, "admit_pairs", observe_admit)
    monkeypatch.setattr(plan_run.lifetime, "run_and_release_serving_supply", _dormant)
    monkeypatch.setattr(plan_run.supply_release, "release_serving_operator_supply", observe_release)
    if case in ("interrupted", "release-interrupted"):
        with pytest.raises(KeyboardInterrupt) as caught:
            owner.run(*inputs, **fixture.arguments)
        assert caught.value is fault
    else:
        expected = Outcome.CLEANUP_UNCONFIRMED if pending else Outcome.REFUSED
        assert owner.run(*inputs, **fixture.arguments) is expected

    (supply, definition, runtime, limit, end), busy = calls
    assert type(supply) is plan_run.PreparedServingOperatorSupply
    assert definition is supply.startup_rerank.definition
    assert runtime is supply.startup_rerank.runtime and limit is supply.startup_rerank.limit
    assert end is fixture.arguments["startup_end"] and busy == (Outcome.REFUSED, False)
    assert releases == ([] if case == "interrupted" else [(supply, supply)])
    assert owner.pending_supply is (supply if pending else None)
    monkeypatch.setattr(pairs, "admit_pairs", _dormant)
    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply", _dormant)
    assert owner.run(*inputs, **fixture.arguments) is Outcome.REFUSED
    assert owner.reconcile() is owner.reconcile() is True
    assert owner.pending_supply is None and fixture.counted == []
    assert releases == [(supply, supply)] * (2 if case in (
        "unconfirmed", "release-interrupted",
    ) else 1)
