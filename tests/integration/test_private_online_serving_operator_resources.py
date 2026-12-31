"""Approved synthetic startup files through the real held source lease."""

from dataclasses import FrozenInstanceError
import json
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_encoder as encoder
from slaif_raggedized_helper import private_online_serving_entry as entry
from slaif_raggedized_helper import private_online_serving_operator_input as inputs
from slaif_raggedized_helper import private_online_serving_operator_resources as supply
from slaif_raggedized_helper import private_online_serving_owner_inventory as inventory
from slaif_raggedized_helper import private_online_serving_policy_observation as observations
from slaif_raggedized_helper import private_online_serving_slots as slots
from slaif_raggedized_helper import private_online_serving_startup_store_lease as lease
from slaif_raggedized_helper import private_online_serving_status as status
from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper import private_policy_capture as policy_capture
from slaif_raggedized_helper import raw_snapshot_selection as selection

import test_private_online_startup_snapshot_policy as policy_fixture
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
from test_private_online_serving_owner_inventory import (
    GRANTS_OK,
    TEMPLATE_ID,
    _prepare as prepare_inventory,
    _selected_rows,
    job_fixture,
)
from test_private_online_serving_startup_store_lease import (
    _record_closes,
    _spy_existing_opens,
    dual,  # noqa: F401
    lease_world,  # noqa: F401
)


def _write_files(root, declaration_data, application_data):
    root.mkdir(mode=0o700)
    declaration_path = root / "serving.json"
    config_path = root / "application.json"
    for path, data in ((declaration_path, declaration_data), (config_path, application_data)):
        path.write_text(json.dumps(data), encoding="utf-8")
        path.chmod(0o600)
    return str(declaration_path), str(config_path)


@pytest.fixture
def approved_files(tmp_path, declaration, app_data):  # noqa: F811
    return _write_files(tmp_path / "approved", declaration, app_data)


def test_checked_files_prepare_exact_unopened_owners(
    approved_files, declaration, app_data, monkeypatch,  # noqa: F811
):
    declaration_path, config_path = approved_files
    end = time.monotonic() + 15.0
    calls = []
    returned = {}
    read_file = checked_file.read_serving_declaration
    load_config = cfg.load_config
    prepare = inputs.prepare

    def read(path, cutoff):
        assert path is declaration_path and cutoff is end
        calls.append("read")
        returned["bytes"] = read_file(path, cutoff)
        return returned["bytes"]

    def load(path):
        assert path is config_path
        calls.append("load")
        returned["config"] = load_config(path)
        return returned["config"]

    def admit(raw, path, *, startup_end):
        assert raw is returned["bytes"] and path is config_path and startup_end is end
        calls.append("prepare")
        returned["prepared"] = prepare(raw, path, startup_end=startup_end)
        return returned["prepared"]

    def unexpected_acquire(*args, **kwargs):
        pytest.fail("preparation started an owner operation")

    monkeypatch.setattr(checked_file, "read_serving_declaration", read)
    monkeypatch.setattr(cfg, "load_config", load)
    monkeypatch.setattr(inputs, "prepare", admit)
    monkeypatch.setattr(encoder.ServingResidentEncoder, "acquire", unexpected_acquire)
    monkeypatch.setattr(stores.ExistingStorePair, "acquire", unexpected_acquire)
    monkeypatch.setattr(policy_capture.PolicyCaptureReader, "capture", unexpected_acquire)
    monkeypatch.setattr(selection._Operation, "load", unexpected_acquire)

    result = supply.prepare_serving_operator_resources(*approved_files, startup_end=end)

    assert calls == ["read", "prepare", "load"]
    assert type(result) is supply.PreparedServingOperatorResources
    assert result.prepared is returned["prepared"] and result.prepared.config is returned["config"]
    assert result.prepared.startup_end is end
    assert result.prepared.roots.model_dump() == app_data["serving_store_roots"]
    admitted = result.prepared.declaration
    for name in ("expected_snapshot_id", "expected_generation"):
        assert getattr(admitted, name) == declaration[name]
    selected = result.startup_selection
    assert type(selected) is entry.PrivateServingStartupSelection and selected.startup_end is end
    for name in ("rerank_profile", "query_profile", "code_scope", "model_scope", "runtime_scope"):
        assert getattr(selected, name) is getattr(admitted, name)
    assert type(result.reader) is policy_capture.PolicyCaptureReader
    assert result.reader._root is admitted.policy_root and result.reader._retained_slot is None
    assert type(result.slots) is slots.ServingOperationSlots
    assert result.slots._total == admitted.total_slots == declaration["total_slots"]
    assert result.slots._per_principal == admitted.per_principal_slots
    assert admitted.per_principal_slots == declaration["per_principal_slots"]
    assert result.slots._active == result.slots._answer_active == 0
    assert not result.slots._live and not result.slots._principals
    views = result.startup_resources
    assert type(views) is entry.PrivateServingStartupSourceViews
    assert views.aggregate_read_cap == admitted.aggregate_read_cap
    assert admitted.aggregate_read_cap == declaration["aggregate_read_cap"]
    assert views.address_capacity == admitted.address_capacity == declaration["address_capacity"]
    assert type(views.resources) is entry.PrivateServingStartupResources
    resident, pair = views.resources.resident, views.resources.pair
    assert type(resident) is encoder.ServingResidentEncoder
    assert type(pair) is stores.ExistingStorePair
    assert resident.end is pair.end is end
    assert resident.encoder_declaration is admitted.encoder_declaration
    assert resident.encoder is pair.original is pair.derived is None
    assert not resident._claimed and not pair._claimed
    assert repr(result) == "PreparedServingOperatorResources(<redacted>)"
    with pytest.raises(FrozenInstanceError):
        result.reader = None


def test_real_source_lease_uses_prepared_owners_and_independent_approved_inventory(
    lease_world, tmp_path, declaration, app_data, monkeypatch,  # noqa: F811
):
    world = lease_world
    policy_root = policy_fixture._make_root(
        tmp_path / "policy-root", policy_fixture.GENERATION, policy_fixture._PAYLOAD,
    )
    declaration.update(
        policy_root=str(policy_root), encoder_declaration=str(world["enc_path"]),
        expected_snapshot_id=world["final_id"], expected_generation=1,
    )
    app_data["serving_store_roots"] = {
        "originals": world["original_root"], "derived": world["derived_root"],
        "snapshots": str(world["root"]),
    }
    paths = _write_files(tmp_path / "approved", declaration, app_data)
    end = time.monotonic() + 28.0
    result = supply.prepare_serving_operator_resources(*paths, startup_end=end)
    prepared = result.prepared
    admitted = prepared.declaration
    approved = prepare_inventory(
        _selected_rows(world, end), snapshot_id=world["final_id"], generation=1, end=end,
    )
    assert type(approved) is inventory.ServingOwnerInventory and approved.end is end
    assert approved.snapshot_id == admitted.expected_snapshot_id
    assert approved.generation == admitted.expected_generation
    assert len(approved.owners) == 2

    views = result.startup_resources
    resident, pair = views.resources.resident, views.resources.pair
    events, selected = [], []
    captured = {}
    originals, derived = _spy_existing_opens(monkeypatch, captured)
    _record_closes(monkeypatch, captured, events)
    state = policy_fixture._spy_reader(
        result.reader, capture_action=lambda _: events.append("capture"),
        read_action=lambda _: events.append("policy"),
    )
    real_load = selection._Operation.load
    real_confirm = selection._confirm_selected_enriched_startup_pointer

    def load(operation, original, derived_store, pointer):
        assert operation.end is end and original is pair.original and derived_store is pair.derived
        events.append("load")
        selected.append((pointer.snapshot_id, pointer.generation))
        return real_load(operation, original, derived_store, pointer)

    def confirm(cutoff, snapshot_id, generation, store_root):
        assert cutoff is end and store_root is prepared.store_root
        assert (snapshot_id, generation) == (approved.snapshot_id, approved.generation)
        assert pair.original._closed and pair.derived._closed
        events.append("pointer")
        return real_confirm(cutoff, snapshot_id, generation, store_root)

    monkeypatch.setattr(selection._Operation, "load", load)
    monkeypatch.setattr(selection, "_confirm_selected_enriched_startup_pointer", confirm)
    try:
        assert resident.acquire() is resident and resident.end is pair.end is end
        observed = lease._lease_startup_source_bindings(
            pair, prepared.roots.originals, prepared.roots.derived, result.reader,
            admitted.expected_snapshot_id, admitted.expected_generation, prepared.store_root,
            resident.encoder, options=lease._StartupSourceBindingOptions(views.aggregate_read_cap),
            owners=approved.owners, grants=GRANTS_OK, restrictions=None, template_id=TEMPLATE_ID,
            policy=job_fixture.POLICY, policy_observation=lambda: job_fixture.POLICY,
        )
        assert type(observed) is observations._StartupSourceBindingResult
        assert observed.snapshot == status.SnapshotObservation(
            world["final_id"], policy_fixture.GENERATION, True,
        )
        core = json.loads(world["staged"].core_bytes)
        assert tuple(observed.revision_bindings) == tuple(core["sources"]["active_revisions"])
        rowless = world["rowless_id"]
        assert observed.revision_bindings[rowless].revision.revision_id == rowless
        assert selected == [(world["final_id"], 1)]
        assert originals == [(prepared.roots.originals, end)]
        assert derived == [(prepared.roots.derived, end)]
        assert originals[0][1] is derived[0][1] is end
        assert len(state["capture"]) == len(state["read"]) == 1
        assert events == ["capture", "load", "derived", "original", "pointer", "policy"]
        assert pair.original._owner.fds == pair.derived._owner.fds == set()
        assert resident.encoder._state == "open"
    finally:
        resident.release()
    assert resident.encoder._state == "closed"


def _assert_cleared_assembly_frame(error):
    frames = []
    trace = error.__traceback__
    while trace is not None:
        if trace.tb_frame.f_code is supply.prepare_serving_operator_resources.__code__:
            frames.append(trace.tb_frame)
        trace = trace.tb_next
    assert len(frames) == 1
    retained = frames[0].f_locals
    assert retained["raw"] is retained["prepared"] is retained["declaration"] is None
    assert retained["declaration_path"] is retained["config_path"] is None
    assert retained["result"] is None


@pytest.mark.parametrize("case", ["file", "app", "typed", "ordinary", "late"])
def test_ordinary_refusals_are_fixed_and_clear_the_assembly_frame(
    approved_files, monkeypatch, case,
):
    end = time.monotonic() + 15.0
    declaration_path, config_path = map(Path, approved_files)
    constructed = []
    real_slots = slots.ServingOperationSlots.__init__

    def observed_slots(owner, total, per_principal):
        constructed.append("slots")
        if case == "typed":
            return real_slots(owner, False, per_principal)
        if case == "ordinary":
            raise OSError("synthetic non-authoritative constructor detail")
        return real_slots(owner, total, per_principal)

    monkeypatch.setattr(slots.ServingOperationSlots, "__init__", observed_slots)
    if case == "file":
        declaration_path.chmod(0o644)
    if case == "app":
        config_path.write_text("{", encoding="utf-8")
    if case == "late":
        monkeypatch.setattr(supply, "time", SimpleNamespace(monotonic=lambda: end))

    with pytest.raises(supply.ServingOperatorResourcesRefused) as refused:
        supply.prepare_serving_operator_resources(*approved_files, startup_end=end)

    error = refused.value
    assert type(error) is supply.ServingOperatorResourcesRefused
    assert error.args == ("private serving operator resources refused",)
    assert error.__cause__ is error.__context__ is None
    assert constructed == ([] if case in ("file", "app") else ["slots"])
    _assert_cleared_assembly_frame(error)


def test_approved_read_then_interrupted_admission_keeps_identity_and_clears_assembly_frame(
    approved_files, monkeypatch,
):
    end = time.monotonic() + 15.0
    fault = KeyboardInterrupt()
    expected = Path(approved_files[0]).read_bytes()

    def interrupted(raw, path, *, startup_end):
        assert raw == expected and path is approved_files[1] and startup_end is end
        raise fault

    monkeypatch.setattr(inputs, "prepare", interrupted)
    with pytest.raises(KeyboardInterrupt) as caught:
        supply.prepare_serving_operator_resources(*approved_files, startup_end=end)

    assert caught.value is fault
    _assert_cleared_assembly_frame(fault)


def test_import_stays_inert_in_fresh_process():
    source = """
import builtins, dataclasses, importlib, io, os, pathlib, socket, subprocess, sys, time, typing
from slaif_raggedized_helper import __name__ as package

name = f"{package}.private_online_serving_operator_resources"

class Guard:
    def find_spec(self, fullname, *args):
        if fullname.startswith(f"{package}.") and fullname != name:
            raise AssertionError(fullname)

def unexpected(*args, **kwargs):
    raise AssertionError('runtime work during import')

sys.meta_path.insert(0, Guard())
builtins.open = io.open = os.open = os.read = unexpected
pathlib.Path.open = pathlib.Path.read_bytes = pathlib.Path.read_text = unexpected
socket.socket = subprocess.Popen = os.fork = unexpected
module = importlib.import_module(name)
assert module.PreparedServingOperatorResources.__module__ == name
"""
    subprocess.run([sys.executable, "-B", "-c", source], check=True, timeout=5)
