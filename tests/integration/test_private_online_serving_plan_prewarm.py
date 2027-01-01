"""Optional warmup binding under the checked plan's existing startup end."""

from dataclasses import replace
import json
from pathlib import Path
import time
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import context_command_input, native_tokenizers
from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper import rerank_pair_admission as pairs
from slaif_raggedized_helper.private_online_serving_encoder import ServingResidentEncoder
from slaif_raggedized_helper.private_online_serving_plan_counts import (
    run_serving_plan_with_approved_counts,
)

from test_private_online_serving_launch import (  # noqa: F401
    declaration, search_owner_world, short_titled_product,
)
from test_private_online_serving_plan import _wire, _write
from test_private_online_serving_plan_journey import journey  # noqa: F401
from test_private_online_serving_plan_run import _dormant, _inputs

Outcome = plan_run.ServingSupplyLifetimeOutcome


@pytest.mark.parametrize(("case", "disposition", "expected"), [
    ("bound", Outcome.CLEAN_STOP, ("prepared", "admitted", "bound", "served", "release")),
    ("wrong-pin", Outcome.REFUSED, ("preparation-refused",)),
    ("pair-refused", Outcome.REFUSED, ("prepared", "pair-refused", "release")),
    ("pair-late", Outcome.REFUSED, ("prepared", "admitted", "release")),
    ("bind-refused", Outcome.REFUSED, ("prepared", "admitted", "bound", "release")),
    ("bind-late", Outcome.REFUSED, ("prepared", "admitted", "bound", "release")),
    ("release-pending", Outcome.CLEANUP_UNCONFIRMED, ("prepared", "admitted", "bound", "release")),
    ("bind-interrupted", None, ("prepared", "admitted", "bound")),
    ("release-interrupted", None, ("prepared", "admitted", "bound", "release")),
], ids=[
    "bound", "wrong-pin", "pair-refused", "pair-late", "bind-refused", "bind-late",
    "release-pending", "bind-interrupted", "release-interrupted",
])
def test_warmup_binding_follows_native_startup(
    journey, monkeypatch, tmp_path, capsys, caplog, case, disposition, expected,  # noqa: F811
):
    marker = "synthetic non-authoritative binding marker"
    warmup = Mock(name=marker, spec=["close"])
    owner = plan_run.ServingPlanRunOwner(warmup=warmup)
    pin = journey.pin
    if case == "wrong-pin":
        pin = "0" * 64
    elif case == "pair-refused":
        rerank_path = Path(journey.row["rerank"]["path"])
        declaration_data = json.loads(rerank_path.read_bytes())
        declaration_data["runtime"]["root"] = str(tmp_path / "absent-api-pair-runtime")
        reference = {"path": str(rerank_path),
                     "sha256": _write(rerank_path, _wire(declaration_data))}
        pin = _write(Path(journey.path), _wire({**journey.row, "rerank": reference}))

    end = time.monotonic() + 28.0
    inputs = _inputs(journey, end, _dormant)
    inputs["gateway_count"] = replace(journey.gateway_count, count_bytes=_dormant)
    prepare = plan_run.plan_supply.prepare_approved_serving_supply
    admit = pairs.admit_pairs
    release = plan_run.supply_release.release_serving_operator_supply
    interruption = KeyboardInterrupt(marker)
    events = []
    prepared = resident = None

    def observe_prepare(path, expected_pin, **kwargs):
        nonlocal prepared, resident
        assert path is journey.path and expected_pin is pin
        assert kwargs.keys() == inputs.keys()
        assert all(kwargs[key] is value for key, value in inputs.items())
        supply = prepare(path, expected_pin, **kwargs)
        assert owner.pending_supply is None
        if case == "wrong-pin":
            assert type(supply) is not plan_run.PreparedServingOperatorSupply
            events.append("preparation-refused")
            return supply
        assert type(supply) is plan_run.PreparedServingOperatorSupply
        prepared = supply
        resident = supply.prepared.resources.startup_resources.resources.resident
        assert type(resident) is ServingResidentEncoder
        assert supply.prepared.inventory.end is resident.end is end
        events.append("prepared")
        return supply

    def expire():
        # The next startup observation reaches the original end exactly.
        monkeypatch.setattr(
            context_command_input, "time", SimpleNamespace(monotonic=lambda: end),
        )

    def observe_admit(definition, runtime, limit, batch, *, operation_end):
        assert owner.pending_supply is prepared
        assert operation_end is end
        rerank = prepared.startup_rerank
        assert definition is rerank.definition and runtime is rerank.runtime
        assert limit is rerank.limit
        try:
            admitted = admit(definition, runtime, limit, batch, operation_end=operation_end)
        except native_tokenizers.TokenizerError:
            events.append("pair-refused")
            raise
        pair, = admitted
        assert type(pair.count) is native_tokenizers.Count
        assert 0 < pair.count.count <= limit and pair.count.mode == "pair"
        assert pair.count.artifact_sha256 == definition.sha256
        events.append("admitted")
        if case == "pair-late":
            expire()
        return admitted

    def bind_warmup(destination, supplied):
        assert destination is resident and supplied is warmup
        assert destination.end is end and destination.encoder is None
        assert owner.pending_supply is prepared
        assert owner.run(journey.path, pin, **inputs) is Outcome.REFUSED
        assert owner.reconcile() is False
        events.append("bound")
        if case == "bind-interrupted":
            raise interruption
        if case == "bind-late":
            expire()
        if case in ("bind-refused", "release-pending", "release-interrupted"):
            raise ValueError(marker)

    def stop(supply):
        assert supply is owner.pending_supply is prepared
        assert resident.encoder is None
        events.append("served")
        process = plan_run.lifetime.process
        return process.PrivateServingProcessOutcome(process.KIND_STOPPED, None)

    def observe_release(supply):
        assert supply is owner.pending_supply is prepared
        first = "release" not in events
        events.append("release")
        if first and case == "release-pending":
            return False
        if first and case == "release-interrupted":
            raise interruption
        return release(supply)

    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply", observe_prepare)
    monkeypatch.setattr(pairs, "admit_pairs", observe_admit)
    monkeypatch.setattr(ServingResidentEncoder, "bind_warmup", bind_warmup, raising=False)
    monkeypatch.setattr(ServingResidentEncoder, "acquire", _dormant)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", stop)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", observe_release)
    monkeypatch.setattr(plan_run.supply_release, "release_serving_operator_supply", observe_release)

    try:
        if disposition is None:
            with pytest.raises(KeyboardInterrupt) as caught:
                owner.run(journey.path, pin, **inputs)
            assert caught.value is interruption
        else:
            result = owner.run(journey.path, pin, **inputs)
            assert result is disposition and marker not in repr(result)
    finally:
        warmup.close()
    warmup.close.assert_called_once_with()
    assert tuple(events) == expected
    assert repr(owner) == "ServingPlanRunOwner(<redacted>)"

    pending = case in ("release-pending", "bind-interrupted", "release-interrupted")
    assert owner.pending_supply is (prepared if pending else None)
    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply", _dormant)
    monkeypatch.setattr(ServingResidentEncoder, "bind_warmup", _dormant)
    assert owner.run(journey.path, pin, **inputs) is Outcome.REFUSED
    assert tuple(events) == expected
    assert owner.reconcile() is owner.reconcile() is True
    assert owner.pending_supply is None
    assert tuple(events) == expected + (("release",) if pending else ())
    captured = capsys.readouterr()
    assert (captured.out, captured.err, caplog.text) == ("", "", "")


def test_caller_closes_warmup_after_count_preflight_refusal(monkeypatch, tmp_path):
    warmup = Mock(spec=["close"])
    owner = plan_run.ServingPlanRunOwner(warmup=warmup)
    monkeypatch.setattr(plan_run.ServingPlanRunOwner, "run", _dormant)
    try:
        result = run_serving_plan_with_approved_counts(
            owner, str(tmp_path / "unopened-plan"), "0" * 64,
            startup_end=time.monotonic() + 20.0, approval=None, evidence=None, gateway=None,
        )
        assert result is Outcome.REFUSED
    finally:
        warmup.close()
    warmup.close.assert_called_once_with()
    assert owner.pending_supply is None and owner.reconcile() is False
