"""Private launch forwarding evidence for prepared citation page inputs."""

from time import monotonic

import pytest
import test_private_online_serving_entry as configured
import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    approved_files,
    app_data,
    declaration,
    prepared_launch,
    search_owner_world,
    short_titled_product,
)

from slaif_raggedized_helper.private_online_page_inventory import (
    PageInventory,
    prepare_page_inventory,
)
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_stores import PageStoreCustody


def _inventory():
    return prepare_page_inventory((), max_pages=1, max_bytes=1024, end=monotonic() + 5.0)


@pytest.mark.parametrize("case", ("prepared", "default", "interrupted"))
def test_page_launch_forwards_to_the_real_connection(
    prepared_launch, monkeypatch, case,  # noqa: F811
):
    fx = prepared_launch
    conn = checked.connection
    supplied = checked.search_fixture.serving.SUPPLIED
    request = configured._raw_head(
        "GET", "/v1/images/" + "a" * 64,
        [(b"Host", b"synthetic-014"), (b"Authorization", b"Bearer " + supplied)],
    )
    state = checked._observe_launch(fx, monkeypatch, [request])
    inventory, custody = _inventory(), PageStoreCustody()
    options = dict(fx.holders)
    if case != "default":
        options.update(page_inventory=inventory, page_store_custody=custody)

    stage_calls = []
    real_stage = conn._stage_image
    fault = KeyboardInterrupt("bounded citation page stage interruption")

    def stage(handoff, end, **kwargs):
        records = kwargs["page_records"]
        assert kwargs["originals"] is None
        stage_calls.append((records, end))
        if case == "interrupted":
            raise fault
        return real_stage(handoff, end, **kwargs)

    monkeypatch.setattr(conn, "_stage_image", stage)
    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            checked._run(fx.prepared, fx.gateway, fx.rerank, options)
        assert caught.value is fault
        expected_frames = {
            "run_private_serving_launch": ("page_inventory", "page_store_custody", "arguments"),
            "serve_private_serving_entry": ("page_records",),
            "serve_private_serving_process": ("page_records",),
            "serve_private_serving_turn": ("page_records",),
            "serve_online_serving_connection": ("page_records",),
            "_dispatch": ("page_records",),
        }
        trace = fault.__traceback__
        while trace is not None:
            frame = trace.tb_frame
            for field in expected_frames.pop(frame.f_code.co_name, ()):
                assert frame.f_locals[field] is None
            trace = trace.tb_next
        assert not expected_frames
        assert configured._read_all(state.inst["peers"][0]) == b""
    else:
        result = checked._run(fx.prepared, fx.gateway, fx.rerank, options)
        assert (result.kind, result.reason) == (checked.launch.process.KIND_STOPPED, None)
        assert configured._read_all(state.inst["peers"][0]).startswith(b"HTTP/1.1 404 ")
    checked._assert_cleanup(state, fx, fault if case == "interrupted" else None)
    (records, end), = stage_calls
    assert end is state.accepted[0][2]
    if case == "default":
        assert records is None
        assert "page_records" not in state.launch_entries[0]
        assert "page_records" not in state.inst["process_kwargs"]
    else:
        assert type(records) is ServingPages
        assert records.inventory is inventory and records.custody is custody
        assert state.launch_entries[0]["page_records"] is records
        assert state.inst["process_kwargs"]["page_records"] is records
    assert custody.pair is None and not custody._reservation.locked()


@pytest.mark.parametrize("case", ("inventory-only", "custody-only", "dict", "other-custody"))
def test_launch_refuses_mismatched_page_inputs(
    approved_files, monkeypatch, case,  # noqa: F811
):
    prepared = checked._unopened_launch(approved_files)
    gateway = configured.entry.PrivateServingStartupGateway()
    rerank = object.__new__(configured.entry.PrivateServingStartupRerank)
    options = checked._holders()
    inventory, custody = _inventory(), PageStoreCustody()
    if case == "inventory-only":
        options.update(page_inventory=inventory)
    elif case == "custody-only":
        options.update(page_store_custody=custody)
    elif case == "dict":
        options.update(page_inventory={}, page_store_custody=custody)
    else:
        options.update(page_inventory=inventory, page_store_custody=options["span_store_custody"])
    monkeypatch.setattr(checked.launch.stop, "serving_stop_scope", checked._unexpected)
    assert checked._run(prepared, gateway, rerank, options) == checked._fixed_setup()


@pytest.mark.parametrize("case", (
    "wrong-root", "borrowed", "dict", "partial-pair", "partial-inventory", "partial-custody",
))
def test_entry_refuses_invalid_page_setup_before_listener(monkeypatch, tmp_path, case):
    snapshots = str(tmp_path / "snapshots")
    payload = configured._fixture_payload()
    payload["serving_store_roots"] = {
        "originals": str(tmp_path / "originals"),
        "derived": str(tmp_path / "derived"),
        "snapshots": snapshots,
    }
    fixture = configured._write_fixture(tmp_path, "page-setup.json", payload)
    inventory, custody = _inventory(), PageStoreCustody()
    if case == "partial-inventory":
        inventory = object.__new__(PageInventory)
    elif case == "partial-custody":
        custody = object.__new__(PageStoreCustody)
    records = ServingPages(inventory, custody)
    if case == "partial-pair":
        records = object.__new__(ServingPages)
    elif case == "dict":
        records = {}
    originals = object.__new__(checked.stores._OriginalStore) if case == "borrowed" else None
    if case == "wrong-root":
        snapshots = str(tmp_path / "other-snapshots")
    monkeypatch.setattr(configured.proc, "serve_private_serving_process", checked._unexpected)
    monkeypatch.setattr(configured.pol, "bootstrap_private_listener", checked._unexpected)
    outcome = configured._entry(
        str(fixture), configured._StopState(), page_records=records,
        store_root=snapshots, originals=originals,
    )
    configured._fixed_refusal(outcome, str(fixture))
