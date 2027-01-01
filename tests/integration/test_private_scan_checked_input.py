"""The checked plan carries one private scan approval to the existing entry."""

from dataclasses import FrozenInstanceError, replace
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_serving_launch as launch
from slaif_raggedized_helper import private_online_serving_operator_supply as supply
from slaif_raggedized_helper import private_online_serving_plan_counts as counts
from slaif_raggedized_helper import private_online_serving_plan_run as run
from slaif_raggedized_helper import private_online_serving_plan_supply as plan
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.private_online_page_inventory import prepare_page_inventory
from slaif_raggedized_helper.private_online_serving_gateway_budget import GatewayTextCounterWithEnd
from slaif_raggedized_helper.private_online_serving_gateway import ServingGatewayBudget
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_stores import PageStoreCustody
from test_private_online_serving_plan_counts import _inputs, _synthetic_declaration
from test_private_online_serving_plan_journey import (  # noqa: F401
    declaration, journey, search_owner_world, short_titled_product,
)
from test_private_scan_answer_journey import scan  # noqa: F401


def _dormant(*args, **kwargs):
    pytest.fail("the bounded fixture reached an operation that must stay dormant")


def _approval(fixture, pin, gateway):
    from slaif_raggedized_helper.private_scan_plan import ScanPlanApproval

    return ScanPlanApproval(
        plan_sha256=pin, pages=fixture.pages, inventory=fixture.inventory,
        authorize=_dormant, allow_image=_dormant, approve_citation=_dormant,
        model=fixture.model, projector_fingerprint=fixture.projector,
        image_budget=ServingGatewayBudget(
            gateway.route_identity, gateway.runtime_scope, GatewayRenderedBudgetRoute(
                256, "synthetic-image-policy", "synthetic-template",
                GatewayRenderedBudgetObserverWithEnd(_dormant),
            ),
        ),
        record_usage=_dormant,
    )


@pytest.mark.parametrize(
    "case", ["missing-inventory", "distinct-inventory", "pin", "both-invalid", "foreign"],
)
def test_scan_approval_refuses_before_plan_read(scan, monkeypatch, case):  # noqa: F811
    pin, inventory = "a" * 64, scan.inventory
    gateway = _synthetic_declaration()
    approval = _approval(scan, pin, gateway)
    end = monotonic() + 10.0
    if case == "missing-inventory":
        inventory = None
    elif case == "distinct-inventory":
        rows = tuple(inventory.lookup(page.work.binding.image_ref.image_id) for page in scan.pages)
        inventory = prepare_page_inventory(rows, max_pages=3, max_bytes=4096, end=end)
        assert inventory is not None and inventory is not approval.inventory
    elif case == "pin":
        approval = replace(approval, plan_sha256="b" * 64)
    elif case == "both-invalid":
        pin = "A" * 64
        approval = replace(approval, plan_sha256=pin)
    else:
        approval = object()
    monkeypatch.setattr(plan.plan_file, "read_approved_serving_plan", _dormant)
    monkeypatch.setattr(supply, "prepare_serving_operator_supply", _dormant)
    result = plan.prepare_approved_serving_supply(
        "/synthetic/plan.json", pin, startup_end=end, gateway_count=gateway,
        count_sequence=_dormant, page_inventory=inventory, scan_approval=approval,
    )
    assert result == launch._configuration_refused()


def test_serving_pages_validates_exact_pair_and_redacts(scan):  # noqa: F811
    pin = "a" * 64
    approval = _approval(scan, pin, _synthetic_declaration())
    pair = (pin, approval)
    custody = PageStoreCustody()
    pages = ServingPages(scan.inventory, custody, pair)
    assert pages.scan_input is pair and pages.custody is custody
    assert repr(pages) == "ServingPages(<redacted>)"
    assert not hasattr(pages, "__dict__")
    with pytest.raises(FrozenInstanceError):
        pages.scan_input = None
    for invalid in ([pin, approval], (pin,), ("b" * 64, approval), (pin, object())):
        with pytest.raises(ValueError, match="^private serving pages unavailable$"):
            ServingPages(scan.inventory, custody, invalid)


@pytest.mark.parametrize("opt_in", [False, True], ids=["ordinary", "approved-scan"])
def test_checked_owner_forwards_scan_input_to_existing_entry(
    journey, tmp_path_factory, monkeypatch, opt_in,  # noqa: F811
):
    # Both shared fixtures use an approved directory. Give the scan its own root.
    scan_fixture = scan.__wrapped__(tmp_path_factory.mktemp("scan-approval"))
    fixture, inventory = journey, scan_fixture.inventory
    end = monotonic() + 28.0
    gateway = replace(fixture.gateway_count, count_bytes=GatewayTextCounterWithEnd(_dormant))
    approval = _approval(scan_fixture, fixture.pin, gateway) if opt_in else None
    prepared, forwarded = [], []
    plan_prepare = plan.prepare_approved_serving_supply
    operator_prepare = supply.prepare_serving_operator_supply
    launch_run = launch.run_private_serving_launch

    def observe_plan(*args, **kwargs):
        assert kwargs["startup_end"] is end and kwargs["page_inventory"] is inventory
        if opt_in:
            assert kwargs["scan_approval"] is approval
        else:
            assert "scan_approval" not in kwargs
        return plan_prepare(*args, **kwargs)

    def observe_supply(*args, **kwargs):
        if opt_in:
            pair = kwargs["scan_input"]
            assert pair[0] == fixture.pin and pair[1] is approval
        else:
            assert "scan_input" not in kwargs
            pair = None
        result = operator_prepare(*args, **kwargs)
        assert type(result) is supply.PreparedServingOperatorSupply and result.scan_input is pair
        assert repr(result) == "PreparedServingOperatorSupply(<redacted>)"
        prepared.append(result)
        return result

    # These are the real owners and launch. Only the terminal entry stays dormant.
    def observe_launch(prepared_launch, **kwargs):
        checked, = prepared
        assert checked.prepared is prepared_launch
        if opt_in:
            assert kwargs["scan_input"] is checked.scan_input
        else:
            assert "scan_input" not in kwargs
        return launch_run(prepared_launch, **kwargs)

    def observe_entry(**kwargs):
        checked, = prepared
        pages = kwargs["page_records"]
        assert type(pages) is ServingPages and pages.inventory is inventory
        assert pages.custody is checked.page_store_custody
        assert pages.scan_input is checked.scan_input
        assert kwargs["originals"] is kwargs["derived"] is None
        assert "scan_input" not in kwargs and "scan_approval" not in kwargs
        forwarded.append(pages)
        return launch.process.PrivateServingProcessOutcome(launch.process.KIND_STOPPED, None)

    monkeypatch.setattr(plan, "prepare_approved_serving_supply", observe_plan)
    monkeypatch.setattr(supply, "prepare_serving_operator_supply", observe_supply)
    monkeypatch.setattr(launch, "run_private_serving_launch", observe_launch)
    monkeypatch.setattr(launch.entry, "serve_private_serving_entry", observe_entry)
    owner = run.ServingPlanRunOwner()
    options = {"scan_approval": approval} if opt_in else {}
    outcome = counts.run_serving_plan_with_approved_counts(
        owner, fixture.path, fixture.pin, startup_end=end, page_inventory=inventory,
        **_inputs(fixture.pin, gateway), **options,
    )
    assert outcome is run.ServingSupplyLifetimeOutcome.CLEAN_STOP
    assert owner.pending_supply is None and owner.reconcile()
    pages, = forwarded
    assert pages.custody.pair is None and not pages.custody._reservation.locked()
    if opt_in:
        checked, = prepared
        invalid = replace(checked, scan_input=(fixture.pin, object()))
        monkeypatch.setattr(launch, "run_private_serving_launch", _dormant)
        assert supply.run_serving_operator_supply(invalid) == launch._configuration_refused()
