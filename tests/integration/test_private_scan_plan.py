"""Offline scan profile binding with real synthetic roster and startup preparation."""

from dataclasses import replace
from time import monotonic

import pytest

from slaif_raggedized_helper.config import ServingStoreRootsConfig
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayGenerator,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_serving_gateway import (
    ServingGatewayBudget,
    prepare_serving_gateway,
)
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    prepare_serving_gateway_budget,
)
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_stores import PageStoreCustody
from slaif_raggedized_helper.private_scan_plan import ScanPlanApproval, bind_scan_profile
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_online_serving_gateway import _association, _synthetic_current
from test_private_scan_answer_journey import scan  # noqa: F401

_PIN = "a" * 64
_OTHER = "b" * 64


def _unexpected(*args, **kwargs):
    pytest.fail("offline scan plan binding reached an operation-owned collaborator")


@pytest.fixture
def startup(scan, tmp_path, monkeypatch):  # noqa: F811
    end = monotonic() + 10.0
    selection, declared = _association(scan.config)
    text = prepare_serving_gateway_budget(
        scan.config, selection.runtime_scope,
        GatewayTextCountDeclaration(
            selection.route_identity, selection.runtime_scope,
            "synthetic-text-count", "synthetic-template", 192, 4096, _unexpected,
        ),
        end=end,
    )
    prepared = prepare_serving_gateway(
        scan.config, selection, declared, end=end, budget=text,
        current=_synthetic_current(selection, declared),
    )
    image = ServingGatewayBudget(
        selection.route_identity, selection.runtime_scope,
        GatewayRenderedBudgetRoute(
            128, "synthetic-image-count", "synthetic-image-template",
            GatewayRenderedBudgetObserverWithEnd(_unexpected),
        ),
    )
    approval = ScanPlanApproval(
        plan_sha256=_PIN, pages=scan.pages, inventory=scan.inventory,
        authorize=_unexpected, allow_image=_unexpected, approve_citation=_unexpected,
        model=scan.model, projector_fingerprint=scan.projector, image_budget=image,
        record_usage=_unexpected,
    )
    roots = ServingStoreRootsConfig(
        originals=scan.root, derived=str(tmp_path / "derived-role"),
        snapshots=str(tmp_path / "snapshot-role"),
    )
    page_records = ServingPages(scan.inventory, PageStoreCustody())
    transports = []
    real_transport = GatewayGenerator._transport_instance

    def transport(generator):
        result = real_transport(generator)
        transports.append((generator, result))
        return result

    monkeypatch.setattr(GatewayGenerator, "_transport_instance", transport)
    monkeypatch.setattr(GatewayTransport, "post_json", _unexpected)
    monkeypatch.setattr(OriginalStore, "read_verified", _unexpected)
    return dict(
        approval=approval, plan_sha256=_PIN, prepared_gateway=prepared,
        selection=selection, page_records=page_records, store_roots=roots,
        output_reserve=24, deadline_seconds=2.0, end=end,
    ), transports


@pytest.mark.parametrize("record_result", [None, _unexpected])
@pytest.mark.parametrize(("plan_deadline", "expected"), [(2.0, 2.0), (8.0, 5.0)])
def test_bind_scan_profile_preserves_startup_authority(
    startup, plan_deadline, expected, record_result,
):
    inputs, transports = startup
    inputs["deadline_seconds"] = plan_deadline
    inputs["approval"] = replace(inputs["approval"], record_result=record_result)
    profile = bind_scan_profile(**inputs)
    approval = inputs["approval"]
    prepared = inputs["prepared_gateway"]
    assert type(profile) is ScanProfile
    assert profile.root == inputs["store_roots"].derived != inputs["store_roots"].originals
    assert profile.inventory is approval.inventory and profile.pages is approval.pages
    assert profile.authorize is approval.authorize
    assert profile.allow_image is approval.allow_image
    assert profile.approve_citation is approval.approve_citation
    assert profile.record_usage is approval.record_usage
    assert profile.record_result is approval.record_result is record_result
    assert profile.model is approval.model
    assert profile.projector_fingerprint == approval.projector_fingerprint
    assert profile.budget is approval.image_budget.route
    assert transports == [(prepared.generator, profile.transport)]
    assert profile.transport.base_url == prepared.generator._config.route.base_url.rstrip("/")
    assert profile.config.route == prepared.generator._config.route
    assert profile.config.deadline_seconds == expected
    assert profile.config.output_reserve_tokens == 24
    assert prepared.generator._config.output_reserve_tokens == 64
    assert prepared.generator._transport is None and prepared.end is inputs["end"]
    assert inputs["page_records"].custody.pair is None


@pytest.mark.parametrize(
    "change",
    [
        "plan", "invalid-pin", "route", "epoch", "runtime", "unready", "end", "expired",
        "inventory", "page", "duplicate-page", "model", "projector", "budget-route",
        "budget-runtime", "budget-capacity", "budget-observer", "reserve", "reserve-capacity",
        "retries", "vision", "json", "no-text-budget", "caller-transport", "bad-record-result",
    ],
)
def test_scan_plan_refuses_before_transport(startup, change):
    inputs, transports = startup
    approval = inputs["approval"]
    selection = inputs["selection"]
    prepared = inputs["prepared_gateway"]
    image = approval.image_budget
    generator = prepared.generator
    config = generator._config
    if change == "bad-record-result":
        inputs["approval"] = replace(approval, record_result=object())
    elif change == "plan":
        inputs["plan_sha256"] = _OTHER
    elif change == "invalid-pin":
        inputs["plan_sha256"] = approval.plan_sha256.upper()
    elif change in ("route", "epoch", "runtime"):
        field, value = {
            "route": ("route_identity", "sha256:" + _OTHER),
            "epoch": ("policy_epoch", selection.policy_epoch + 1),
            "runtime": ("runtime_scope", "other-runtime"),
        }[change]
        inputs["selection"] = replace(selection, **{field: value})
    elif change == "unready":
        observation = replace(prepared.observation, ready=False)
        inputs["prepared_gateway"] = replace(prepared, observation=observation)
    elif change == "end":
        inputs["end"] += 1.0
    elif change == "expired":
        inputs["end"] = monotonic() - 1.0
        inputs["prepared_gateway"] = replace(prepared, end=inputs["end"])
    elif change == "inventory":
        inventory = object.__new__(type(approval.inventory))
        inputs["page_records"] = replace(inputs["page_records"], inventory=inventory)
    elif change in ("page", "duplicate-page", "model", "projector"):
        first = approval.pages[0]
        field, value = {
            "page": ("pages", (replace(first, revision=approval.pages[-1].revision),)),
            "duplicate-page": ("pages", (first, first)),
            "model": ("model", approval.model.model_copy(update={"name": "other-model"})),
            "projector": ("projector_fingerprint", "sha256:" + _OTHER),
        }[change]
        inputs["approval"] = replace(approval, **{field: value})
    elif change in ("budget-route", "budget-runtime", "budget-capacity", "budget-observer"):
        invalid = {
            "budget-route": replace(image, route_identity="sha256:" + _OTHER),
            "budget-runtime": replace(image, runtime_scope="other-runtime"),
            "budget-capacity": replace(image, route=replace(image.route, context_capacity=193)),
            "budget-observer": replace(image, route=replace(image.route, observe=_unexpected)),
        }[change]
        inputs["approval"] = replace(approval, image_budget=invalid)
    elif change == "reserve":
        inputs["output_reserve"] = 65
    elif change == "reserve-capacity":
        inputs["output_reserve"] = 24
        inputs["approval"] = replace(approval, image_budget=replace(
            image, route=replace(image.route, context_capacity=24),
        ))
    elif change == "retries":
        generator._config = config.model_copy(update={"max_retries": 1})
    elif change in ("vision", "json"):
        key = "vision" if change == "vision" else "json_mode"
        caps = config.route.capabilities.model_copy(update={key: False})
        generator._config = config.model_copy(update={
            "route": config.route.model_copy(update={"capabilities": caps}),
        })
    elif change == "no-text-budget":
        generator._rendered_budget = None
    elif change == "caller-transport":
        generator._transport = GatewayTransport(config.route.base_url, timeout_seconds=5.0)

    with pytest.raises(ValueError, match="^private scan plan binding refused$") as caught:
        bind_scan_profile(**inputs)
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert transports == []
    assert inputs["page_records"].custody.pair is None

def test_plan_refuses_result_observer_replacement_during_startup(startup, monkeypatch):
    inputs, transports = startup
    approval = replace(inputs["approval"], record_result=_unexpected)
    inputs["approval"] = approval
    transport = GatewayGenerator._transport_instance
    swapped = []

    def replace_observer(generator):
        result = transport(generator)
        object.__setattr__(approval, "record_result", None)
        swapped.append(approval.record_result)
        return result

    monkeypatch.setattr(GatewayGenerator, "_transport_instance", replace_observer)
    with pytest.raises(ValueError, match="^private scan plan binding refused$"):
        bind_scan_profile(**inputs)
    assert len(transports) == 1 and swapped == [None] and approval.record_result is None
