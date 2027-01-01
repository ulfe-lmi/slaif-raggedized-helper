"""Checked synthetic plan inputs at the operator preparation boundary."""

from dataclasses import replace
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_serving_plan_counts as counts
from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper import private_online_serving_plan_supply as plan_supply
from slaif_raggedized_helper.private_online_page_inventory import (
    PageInventory,
    prepare_page_inventory,
)
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCounterWithEnd,
)

from test_private_online_page_read import prepare as prepare_pages  # noqa: F401
from test_private_online_serving_plan_counts import _inputs, _synthetic_declaration
from test_private_online_serving_plan_supply import (  # noqa: F401
    app_data,
    approved_supply,
    checked_supply,
    declaration,
    dual,
    lease_world,
)

Outcome = plan_run.ServingSupplyLifetimeOutcome


def _dormant(*args, **kwargs):
    pytest.fail("the bounded test reached an operation expected to stay dormant")


def test_checked_owner_forwards_inventory_identity_and_startup_end(
    approved_supply, prepare_pages, monkeypatch,  # noqa: F811
):
    approved = approved_supply
    _, record, *_ = prepare_pages()
    end = approved.arguments["startup_end"]
    inventory = prepare_page_inventory(
        (record,), max_pages=1, max_bytes=len(record.png), end=end,
    )
    gateway_declaration = replace(
        approved.arguments["gateway_count"], count_bytes=GatewayTextCounterWithEnd(_dormant),
    )
    inputs = _inputs(approved.pin, gateway_declaration)
    path = str(approved.path)
    calls = []

    def observe(*args, **kwargs):
        assert args == (
            approved.row["declaration_path"], approved.row["config_path"],
            approved.row["batch"]["path"], approved.row["batch"]["sha256"],
        )
        assert kwargs["startup_end"] is end
        assert kwargs["gateway_count"] is gateway_declaration
        assert kwargs["count_sequence"] is inputs["evidence"].counter
        calls.append(kwargs)
        return plan_supply.launch._configuration_refused()

    monkeypatch.setattr(plan_supply.supply, "prepare_serving_operator_supply", observe)
    monkeypatch.setattr(plan_run.lifetime, "run_and_release_serving_supply", _dormant)
    run = counts.run_serving_plan_with_approved_counts
    owner = plan_run.ServingPlanRunOwner()

    # Malformed input and a mismatched approval pin both leave the owner unused.
    assert run(owner, path, approved.pin, startup_end=end, page_inventory=object(),
               **inputs) is Outcome.REFUSED
    assert run(owner, path, "0" * 64, startup_end=end, page_inventory=inventory,
               **inputs) is Outcome.REFUSED
    assert calls == [] and owner.reconcile() is False

    # A changed plan under its original pin consumes the attempt without reaching supply.
    original = approved.path.read_bytes()
    approved.path.write_bytes(original + b"\n")
    mismatched = plan_run.ServingPlanRunOwner()
    assert run(mismatched, path, approved.pin, startup_end=end, page_inventory=inventory,
               **inputs) is Outcome.REFUSED
    assert calls == [] and mismatched.reconcile() is True
    approved.path.write_bytes(original)

    assert run(owner, path, approved.pin, startup_end=end, page_inventory=inventory,
               **inputs) is Outcome.REFUSED
    assert len(calls) == 1 and calls[0]["page_inventory"] is inventory
    assert owner.pending_supply is None and owner.reconcile() is True
    assert run(owner, path, approved.pin, startup_end=end, page_inventory=inventory,
               **inputs) is Outcome.REFUSED
    assert len(calls) == 1

    default_owner = plan_run.ServingPlanRunOwner()
    assert run(default_owner, path, approved.pin, startup_end=end, **inputs) is Outcome.REFUSED
    assert len(calls) == 2 and "page_inventory" not in calls[1]


def test_malformed_inventory_refuses_at_each_direct_boundary(monkeypatch):
    end = monotonic() + 10.0
    pin = "a" * 64
    path = "/synthetic/page-plan.json"
    gateway = _synthetic_declaration()
    inputs = _inputs(pin, gateway)
    malformed = object.__new__(PageInventory)

    monkeypatch.setattr(plan_supply.plan_file, "read_approved_serving_plan", _dormant)
    prep = plan_supply.prepare_approved_serving_supply
    kwargs = dict(
        startup_end=end, page_inventory=malformed, gateway_count=gateway,
        count_sequence=inputs["evidence"].counter,
    )
    assert prep(path, pin, **kwargs) == plan_supply.launch._configuration_refused()

    monkeypatch.setattr(plan_supply, "prepare_approved_serving_supply", _dormant)
    owner = plan_run.ServingPlanRunOwner()
    assert owner.run(path, pin, **kwargs) is Outcome.REFUSED
    assert owner.pending_supply is None and owner.reconcile() is True

    unused = plan_run.ServingPlanRunOwner()
    monkeypatch.setattr(plan_run.ServingPlanRunOwner, "run", _dormant)
    assert counts.run_serving_plan_with_approved_counts(
        unused, path, pin, startup_end=end, page_inventory=malformed, **inputs,
    ) is Outcome.REFUSED
    assert unused.reconcile() is False
