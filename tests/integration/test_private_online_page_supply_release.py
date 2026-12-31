"""Private page supply admission and quiescent release with synthetic stores."""

from dataclasses import replace
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_serving_operator_supply as supply
from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper.private_online_page_inventory import (
    PageInventory,
    prepare_page_inventory,
)
from slaif_raggedized_helper.private_online_serving_supply_release import (
    release_serving_operator_supply,
)

from slaif_raggedized_helper.source_admission import OriginalStore

from test_private_online_page_inventory import prepare  # noqa: F401
from test_private_online_serving_operator_supply import (  # noqa: F401
    app_data,
    batch_fixture,
    budget_builder,
    checked_supply,
    declaration,
    dual,
    lease_world,
)
from test_private_online_serving_supply_release import (
    _known_pending,
    _startup,
    _unexpected,
    operator_supply,  # noqa: F401
    prepared_launch,  # noqa: F401
    search_owner_world,  # noqa: F401
    short_titled_product,  # noqa: F401
)


@pytest.fixture
def roster(prepare, monkeypatch):  # noqa: F811
    read_verified = OriginalStore.read_verified
    _, record, *_ = prepare()
    # The page fixture's read observer belongs to its own original store.
    monkeypatch.setattr(OriginalStore, "read_verified", read_verified)
    inventory = prepare_page_inventory(
        (record,), max_pages=1, max_bytes=len(record.png), end=monotonic() + 10.0,
    )
    assert inventory.lookup(record.binding.image_ref.image_id).png == record.png
    return inventory


def test_preparation_and_launch_boundary(checked_supply, roster, monkeypatch):  # noqa: F811
    fixture = checked_supply

    def prepare_supply(**kwargs):
        return supply.prepare_serving_operator_supply(
            *fixture.paths, fixture.digest, startup_end=monotonic() + 28.0,
            **fixture.inputs, **kwargs,
        )

    opted_in = prepare_supply(page_inventory=roster)
    again = prepare_supply(page_inventory=roster)
    ordinary = prepare_supply()
    for prepared in (opted_in, again, ordinary):
        assert type(prepared) is supply.PreparedServingOperatorSupply
    assert opted_in.page_inventory is again.page_inventory is roster
    assert type(opted_in.page_store_custody) is stores.PageStoreCustody
    assert type(again.page_store_custody) is stores.PageStoreCustody
    assert opted_in.page_store_custody is not again.page_store_custody
    assert opted_in.page_store_custody.pair is None
    assert ordinary.page_inventory is ordinary.page_store_custody is None

    calls = []
    sentinel = object()

    def observe_launch(prepared, **arguments):
        calls.append((prepared, arguments))
        return sentinel

    monkeypatch.setattr(supply.launch, "run_private_serving_launch", observe_launch)
    assert supply.run_serving_operator_supply(opted_in) is sentinel
    assert supply.run_serving_operator_supply(ordinary) is sentinel
    assert calls[0][0] is opted_in.prepared
    assert calls[0][1]["page_inventory"] is roster
    assert calls[0][1]["page_store_custody"] is opted_in.page_store_custody
    assert calls[1][0] is ordinary.prepared
    assert calls[0][1].keys() - calls[1][1].keys() == {"page_inventory", "page_store_custody"}
    assert "page_inventory" not in calls[1][1] and "page_store_custody" not in calls[1][1]


@pytest.mark.parametrize("kind", ["wrong-type", "unprepared", "subclass"])
def test_malformed_inventory_refuses_before_launch_preparation(monkeypatch, kind):
    class Subclass(PageInventory):
        pass

    bad = {
        "wrong-type": {},
        "unprepared": object.__new__(PageInventory),
        "subclass": object.__new__(Subclass),
    }[kind]
    monkeypatch.setattr(supply.launch, "prepare_private_serving_launch", _unexpected)
    result = supply.prepare_serving_operator_supply(
        "", "", "", "", startup_end=monotonic() + 10.0,
        grants=batch_fixture.GRANTS_OK, restrictions=batch_fixture.RESTRICTIONS,
        template_id=batch_fixture.TEMPLATE_ID, policy=batch_fixture.POLICY,
        policy_observation=lambda: batch_fixture.POLICY,
        gateway_count=budget_builder.GatewayTextCountDeclaration(
            "route", "runtime", "tokenizer", "template", 512, 4096, _unexpected,
        ),
        rerank=object.__new__(supply.RerankAttachmentInputs),
        count=1, budget=1, count_sequence=len,
        output_reserve=1, deadline_seconds=1.0, page_inventory=bad,
    )
    assert result == supply.launch._configuration_refused()


@pytest.mark.parametrize("kind", ["inventory-only", "custody-only", "wrong-owner", "uninitialized"])
def test_malformed_pair_refuses_before_launch_or_cleanup(
    operator_supply, roster, monkeypatch, kind,  # noqa: F811
):
    inventory, custody = {
        "inventory-only": (roster, None),
        "custody-only": (None, stores.PageStoreCustody()),
        "wrong-owner": (roster, stores.SearchStoreCustody()),
        "uninitialized": (roster, object.__new__(stores.PageStoreCustody)),
    }[kind]
    original_supply = operator_supply
    malformed = replace(original_supply, page_inventory=inventory, page_store_custody=custody)
    holder = original_supply.span_store_custody
    pending = _known_pending(original_supply, holder)
    try:
        with monkeypatch.context() as observe:
            observe.setattr(supply.launch, "run_private_serving_launch", _unexpected)
            observe.setattr(holder, "retry_release", _unexpected)
            outcome = supply.run_serving_operator_supply(malformed)
            assert outcome == supply.launch._configuration_refused()
            assert release_serving_operator_supply(malformed) is False
            assert holder.pair is pending
    finally:
        holder.retry_release()


@pytest.mark.parametrize("interrupted", [False, True])
def test_page_pending_retries_after_independent_cleanup(
    operator_supply, roster, monkeypatch, interrupted,  # noqa: F811
):
    holder = stores.PageStoreCustody()
    prepared = replace(operator_supply, page_inventory=roster, page_store_custody=holder)
    span = _known_pending(prepared, prepared.span_store_custody)
    root = prepared.prepared.resources.prepared.roots.originals
    page = stores.ExistingStorePair(monotonic() + 15.0)
    startup = _startup(prepared).pair
    startup.acquire_original(root)
    holder.reserve()
    holder.attach(page)
    page.acquire_original(root)
    original = page.original
    held = set(original._owner.fds)
    with original._read_guard, pytest.raises(stores.StorePairError):
        page.release()
    assert holder.settle() is False

    fault = KeyboardInterrupt("synthetic page cleanup interruption")
    events = []
    close = original.close
    startup_release = startup.release

    def observe_page():
        assert span.derived._closed
        events.append("page")
        if interrupted:
            raise fault
        close()

    def observe_startup():
        events.append("startup")
        startup_release()

    try:
        with monkeypatch.context() as observe:
            observe.setattr(original, "close", observe_page)
            observe.setattr(startup, "release", observe_startup)
            with original._read_guard:
                if interrupted:
                    with pytest.raises(KeyboardInterrupt) as caught:
                        release_serving_operator_supply(prepared)
                    assert caught.value is fault
                else:
                    assert release_serving_operator_supply(prepared) is False
        assert events == ["page", "startup"]
        assert startup.original._closed and prepared.span_store_custody.pair is None
        assert holder.pair is page and page.original is original and page.derived is None
        assert original._owner.fds == held and not holder._reservation.locked()
        assert release_serving_operator_supply(prepared) is True
        assert holder.pair is None and original._closed and not original._owner.fds
        with monkeypatch.context() as clean:
            clean.setattr(original, "close", _unexpected)
            clean.setattr(startup, "release", _unexpected)
            clean.setattr(holder, "retry_release", _unexpected)
            assert release_serving_operator_supply(prepared) is True
            assert release_serving_operator_supply(prepared) is True
    finally:
        for route_holder in (prepared.span_store_custody, holder):
            if route_holder.pair is not None:
                route_holder.retry_release()
        startup.release()
