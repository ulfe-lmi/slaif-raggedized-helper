"""The configured entry uses the one approved prepared application object."""

import json
import time
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_online_serving_entry as entry
from slaif_raggedized_helper import private_online_serving_operator_resources as supply
from slaif_raggedized_helper import private_online_serving_stores as stores

import test_private_online_serving_configured_search_custody as search_fixture
import test_private_online_serving_encoder as encoder_fixture
import test_private_online_serving_entry as entry_fixture
import test_private_online_serving_operator_resources as operator_fixture
import test_private_online_serving_published_source_journey as source_fixture
from test_private_online_search_owner import (  # noqa: F401
    search_owner_world,
    short_titled_product,
)
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
from test_private_online_serving_operator_resources import approved_files  # noqa: F401
from test_rerank_normal_composition import OWNER, _profile_inputs


def _prepared_dependencies(bundle):
    return dict(
        reader=bundle.reader,
        slots=bundle.slots,
        startup_selection=bundle.startup_selection,
        startup_resources=bundle.startup_resources,
        revision_bindings=None,
        expected_snapshot_id=bundle.prepared.declaration.expected_snapshot_id,
        expected_generation=bundle.prepared.declaration.expected_generation,
        store_root=bundle.prepared.store_root,
    )


def _prepare_search(tmp_path, monkeypatch, world, fx, declaration_data, cleanup):
    resident_root = tmp_path / "resident"
    resident_root.mkdir(mode=0o700)
    resident = encoder_fixture._serving_world(
        resident_root, monkeypatch, tokenizer_path=fx["d"]["defs"][1].artifact,
        native_runtime=fx["d"]["runtime"],
    )
    profile = world["prepared"].profile
    fingerprint = world["prepared"].worker.tokenizer_fingerprint
    profile_config, manifest, worker, scope, facts = _profile_inputs(fingerprint)
    worker = replace(worker, epoch=world["observed"].policy_epoch)
    payload = json.loads(Path(world["config_path"]).read_bytes())
    payload["profiles"] = [p.model_dump(mode="json") for p in profile_config.profiles]
    startup = entry_fixture._startup(
        query_profile=profile.selection.query.name, rerank_profile=profile.selection.rerank.name,
        startup_end=time.monotonic() + 20.0,
    )
    declaration_data.update(
        policy_root=world["reader"]._root,
        encoder_declaration=str(resident["enc_path"]),
        expected_snapshot_id=fx["final1"],
        expected_generation=1,
        query_profile=startup.query_profile,
        rerank_profile=startup.rerank_profile,
        code_scope=startup.code_scope,
        model_scope=startup.model_scope,
        runtime_scope=startup.runtime_scope,
    )
    paths = operator_fixture._write_files(tmp_path / "approved", declaration_data, payload)
    file_calls = []
    real_read = operator_fixture.checked_file.read_serving_declaration
    real_load = cfg.load_config

    def read(path, end):
        assert path is paths[0] and end is startup.startup_end
        file_calls.append(("declaration", path))
        return real_read(path, end)

    def load(path):
        config = real_load(path)
        file_calls.append(("application", path, config))
        return config

    monkeypatch.setattr(operator_fixture.checked_file, "read_serving_declaration", read)
    monkeypatch.setattr(cfg, "load_config", load)
    bundle = supply.prepare_serving_operator_resources(*paths, startup_end=startup.startup_end)
    # A second application read would now encounter the distinct fixture bytes.
    Path(paths[1]).write_text("{", encoding="utf-8")
    approved = operator_fixture.prepare_inventory(
        operator_fixture._selected_rows(fx, startup.startup_end),
        snapshot_id=fx["final1"], generation=1, end=startup.startup_end,
    )
    selected, route = entry.pss.configured_online_selection(
        bundle.prepared.config, world["observed"], startup.rerank_profile, startup.query_profile,
        code_scope=startup.code_scope, model_scope=startup.model_scope,
        runtime_scope=startup.runtime_scope,
    )

    def unexpected_render(*args, **kwargs):
        pytest.fail("the search witness reached answer budget rendering")

    gateway = entry.PrivateServingStartupGateway(
        current=entry_fixture._synthetic_current(selected, route),
        budget=entry_fixture._budget(selected, unexpected_render),
    )
    rerank = entry.PrivateServingStartupRerank(
        client=world["client"], manifest=manifest, worker=worker, gate_evidence=facts,
        serving_scope=scope, definition=world["definition"], runtime=world["runtime"],
        limit=world["prepared"].limit,
    )
    custody = stores.SearchStoreCustody()
    revision = fx["membership_entries"][0].revision_id
    supplied = search_fixture.serving.SUPPLIED
    queue = [
        search_fixture._search_request_body(),
        source_fixture._get(f"/v1/sources/{revision}", supplied),
        entry_fixture._health_head(),
        entry_fixture._ready_head(b"Bearer " + supplied),
    ]
    inst = search_fixture._instrument(monkeypatch, world, fx, custody, queue)
    cleanup.callback(search_fixture._closed_peers, inst["peers"])
    deps = inst["deps"] | _prepared_dependencies(bundle)
    deps.update(
        encoder=None, owners=approved.owners, selection=None, snapshot=None, composition=None,
        gateway=None, profile=None, startup_gateway=gateway, startup_rerank=rerank,
    )
    return bundle, approved, custody, inst, deps, paths, file_calls, revision


def test_prepared_checked_files_reach_configured_source_and_search(
    search_owner_world, tmp_path, monkeypatch, declaration,  # noqa: F811
):
    fx = search_owner_world
    world = search_fixture._world(tmp_path, monkeypatch, fx, "loaded-app")
    with ExitStack() as cleanup:
        cleanup.callback(world["transport"].close)
        cleanup.callback(world["client"].close)
        bundle, approved, custody, inst, deps, paths, file_calls, revision = _prepare_search(
            tmp_path, monkeypatch, world, fx, declaration, cleanup,
        )
        prepared = bundle.prepared
        end = prepared.startup_end
        pair = bundle.startup_resources.resources.pair
        resident = bundle.startup_resources.resources.resident
        leases, selections, gateway_runs, rerank_runs, releases = [], [], [], [], []
        pairs = []
        real_lease = entry.startup_lease._lease_startup_source_bindings
        real_gateway = entry.psg.prepare_serving_gateway
        real_rerank = entry.rsq._prepare_retained_rerank_runtime
        real_release = entry.pse.ServingResidentEncoder.release
        real_acquire = stores.ExistingStorePair.acquire

        def acquire(owner, original_root, derived_root):
            pairs.append(owner)
            return real_acquire(owner, original_root, derived_root)

        def lease(*args, **kwargs):
            assert args[:8] == (
                pair, prepared.roots.originals, prepared.roots.derived, bundle.reader,
                approved.snapshot_id, approved.generation, prepared.store_root, resident.encoder,
            )
            assert pair.end is resident.end is approved.end is end
            assert kwargs["owners"] is approved.owners
            result = real_lease(*args, **kwargs)
            assert pair.original._closed and pair.derived._closed
            assert pair.original._owner.fds == pair.derived._owner.fds == set()
            leases.append(result)
            return result

        def gateway(config, *args, **kwargs):
            assert config is prepared.config.generator and kwargs["end"] is end
            gateway_runs.append(config)
            return real_gateway(config, *args, **kwargs)

        def rerank(client, config, *args, **kwargs):
            assert config is prepared.config and kwargs["end"] is end
            rerank_runs.append(config)
            return real_rerank(client, config, *args, **kwargs)

        def release(owner):
            assert inst["listeners"][0].fileno() == -1
            releases.append(owner)
            return real_release(owner)

        entry_fixture._selection_spy(monkeypatch, selections)
        monkeypatch.setattr(entry.startup_lease, "_lease_startup_source_bindings", lease)
        monkeypatch.setattr(entry.psg, "prepare_serving_gateway", gateway)
        monkeypatch.setattr(entry.rsq, "_prepare_retained_rerank_runtime", rerank)
        monkeypatch.setattr(entry.pse.ServingResidentEncoder, "release", release)
        monkeypatch.setattr(stores.ExistingStorePair, "acquire", acquire)
        result = entry_fixture._entry(bundle, inst["stop"], **deps)

        assert (result.kind, result.reason) == (entry.proc.KIND_STOPPED, None)
        assert len(file_calls) == 2 and file_calls[0] == ("declaration", paths[0])
        assert file_calls[1][:2] == ("application", paths[1])
        assert file_calls[1][2] is prepared.config
        assert inst["loads"] == []
        assert len(leases) == len(selections) == len(gateway_runs) == len(rerank_runs) == 1
        assert selections[0][0][0] is prepared.config
        assert selections[0][0][1] is leases[0].snapshot
        assert leases[0].snapshot.snapshot_id == fx["final1"] and leases[0].snapshot.ready
        assert releases == [resident] and resident.encoder._state == "closed"
        process = inst["process_kwargs"]
        assert process["reader"] is bundle.reader and process["slots"] is bundle.slots
        assert process["revision_bindings"] is leases[0].revision_bindings
        assert process["store_roots"] is prepared.roots and process["store_custody"] is custody
        assert process["accept_wait_seconds"] == prepared.process.accept_wait_seconds
        assert process["operation_duration_seconds"] == prepared.process.operation_duration_seconds
        ready_projection = entry.pss.project_readiness(
            process["selection"], snapshot=process["snapshot"],
            policy=entry.pss.PolicyObservation(approved.generation, True),
            gateway=process["gateway"], profile=process["profile"], fallback=process["fallback"],
        )
        assert ready_projection.status == entry.pss.READINESS_READY, ready_projection.reasons
        assert len(inst["leaf_calls"]) == 1
        leaf = inst["leaf_calls"][0][1]
        operation_end = leaf["end"]
        assert operation_end > end and leaf["store_roots"] is prepared.roots
        assert leaf["store_custody"] is custody and leaf["slots"] is bundle.slots
        assert leaf["originals"] is leaf["derived"] is None
        search, source, health, ready = inst["peers"]
        body = json.loads(search_fixture._read_wire(search)[1])
        assert body.get("status") == "success", body
        assert body["snapshot_id"] == fx["final1"]
        assert len(body["hits"]) == 2
        assert set(world["transport"].results(OWNER)) == {body["request_id"]}
        assert json.loads(search_fixture._read_wire(source)[1])["revision_id"] == revision
        assert search_fixture._read_wire(health)[1] == b"alive"
        assert search_fixture._read_wire(ready)[1] == b"ready"
        assert inst["opens"] == [
            ("open-original", prepared.roots.originals, end),
            ("open-derived", prepared.roots.derived, end),
            ("open-original", prepared.roots.originals, operation_end),
            ("open-derived", prepared.roots.derived, operation_end),
        ]
        assert all(row[2] is end for row in inst["opens"][:2])
        assert all(row[2] is operation_end for row in inst["opens"][2:])
        startup_pair, operation_pair = pairs
        assert startup_pair is pair and operation_pair.end is operation_end
        assert operation_pair.original._closed and operation_pair.derived._closed
        assert operation_pair.original._owner.fds == operation_pair.derived._owner.fds == set()
        assert custody.pair is None and bundle.slots._active == 0


@pytest.fixture
def bundle(approved_files):  # noqa: F811
    return supply.prepare_serving_operator_resources(
        *approved_files, startup_end=time.monotonic() + 10.0,
    )


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unavailable startup phase")


@pytest.mark.parametrize("case", (
    "foreign", "bare-config", "incomplete-bundle", "incomplete-prepared", "foreign-declaration",
    "copied-listener", "copied-process", "copied-roots", "profile", "scope",
    "distinct-end", "nonfinite-end", "snapshot", "generation", "reader", "slots",
    "startup-resources", "matching-partial-listener", "matching-malformed-process",
))
def test_bad_prepared_forms_refuse_before_work(bundle, monkeypatch, case):
    prepared = bundle.prepared
    overrides = {}
    if case == "foreign":
        supplied = SimpleNamespace(prepared=prepared)
    elif case == "bare-config":
        supplied = prepared.config
    elif case == "incomplete-bundle":
        supplied = object.__new__(type(bundle))
    elif case == "incomplete-prepared":
        supplied = replace(bundle, prepared=object.__new__(type(prepared)))
    elif case == "foreign-declaration":
        supplied = replace(bundle, prepared=replace(prepared, declaration=object()))
    elif case.startswith("copied-"):
        field = case.removeprefix("copied-")
        supplied = replace(bundle, prepared=replace(
            prepared, **{field: getattr(prepared, field).model_copy()},
        ))
    elif case == "matching-partial-listener":
        listener = type(prepared.listener).model_construct(
            port=prepared.listener.port, backlog=prepared.listener.backlog,
        )
        config = prepared.config.model_copy(update={"serving_listener": listener})
        supplied = replace(bundle, prepared=replace(prepared, config=config, listener=listener))
    elif case == "matching-malformed-process":
        process = prepared.process.model_copy(update={"operation_duration_seconds": True})
        config = prepared.config.model_copy(update={"serving_process": process})
        supplied = replace(bundle, prepared=replace(prepared, config=config, process=process))
    elif case in ("profile", "scope", "distinct-end", "nonfinite-end"):
        distinct = float(str(prepared.startup_end))
        assert distinct == prepared.startup_end and distinct is not prepared.startup_end
        change = {
            "profile": {"rerank_profile": "other-profile"},
            "scope": {"runtime_scope": "other-scope"},
            "distinct-end": {"startup_end": distinct},
            "nonfinite-end": {"startup_end": float("inf")},
        }[case]
        startup = replace(bundle.startup_selection, **change)
        supplied = replace(bundle, startup_selection=startup)
        overrides["startup_selection"] = startup
    else:
        supplied = bundle
        field, value = {
            "snapshot": ("expected_snapshot_id", "sha256:" + "1" * 64),
            "generation": ("expected_generation", True),
            "reader": ("reader", object()),
            "slots": ("slots", object()),
            "startup-resources": ("startup_resources", object()),
        }[case]
        overrides[field] = value
    monkeypatch.setattr(cfg, "load_config", _unexpected)
    monkeypatch.setattr(entry.psop, "observe_startup_snapshot_policy", _unexpected)
    monkeypatch.setattr(entry.pse.ServingResidentEncoder, "acquire", _unexpected)
    monkeypatch.setattr(entry.startup_lease, "_lease_startup_source_bindings", _unexpected)
    monkeypatch.setattr(entry.proc, "serve_private_serving_process", _unexpected)
    result = entry_fixture._entry(
        supplied, entry_fixture._StopState(), **(_prepared_dependencies(bundle) | overrides),
    )
    assert result == entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)


def test_elapsed_prepared_startup_reaches_real_health_and_unavailable(bundle, monkeypatch):
    monkeypatch.setattr(cfg, "load_config", _unexpected)
    monkeypatch.setattr(entry.pse.ServingResidentEncoder, "acquire", _unexpected)
    monkeypatch.setattr(entry.startup_lease, "_lease_startup_source_bindings", _unexpected)
    end = bundle.prepared.startup_end
    monkeypatch.setattr(entry, "time", SimpleNamespace(monotonic=lambda: end))
    stop = entry_fixture._StopState()
    with entry_fixture._loopback_listener() as listener:
        witness = entry_fixture._full_turn_witness(monkeypatch, listener, stop)
        with witness["peer_one"] as health, witness["peer_two"] as ready:
            result = entry_fixture._entry(bundle, stop, **_prepared_dependencies(bundle))
            assert search_fixture._read_wire(health)[1] == b"alive"
            assert search_fixture._read_wire(ready)[1] == b"unavailable"
        assert listener.fileno() == -1
    assert (result.kind, result.reason) == (entry.proc.KIND_STOPPED, None)
    assert len(witness["turns"]) == 2
    assert not bundle.startup_resources.resources.pair._claimed


def test_prepared_interruption_keeps_identity_and_clears_the_entry_frame(bundle, monkeypatch):
    failure = KeyboardInterrupt("synthetic prepared startup interruption")

    def interrupted():
        raise failure

    monkeypatch.setattr(cfg, "load_config", _unexpected)
    monkeypatch.setattr(entry, "time", SimpleNamespace(monotonic=interrupted))
    with pytest.raises(KeyboardInterrupt) as caught:
        entry_fixture._entry(bundle, entry_fixture._StopState(), **_prepared_dependencies(bundle))
    assert caught.value is failure
    trace = failure.__traceback__
    frames = []
    while trace is not None:
        frame = trace.tb_frame
        if frame.f_globals.get("__name__") == entry.__name__:
            frames.append(frame)
        trace = trace.tb_next
    assert len(frames) == 1 and frames[0].f_code.co_name == "serve_private_serving_entry"
    locals_after = frames[0].f_locals
    for field in ("config_path", "config", "listener", "process", "startup_resources"):
        assert locals_after[field] is None
    assert all(value is not bundle and value is not bundle.prepared
               for value in locals_after.values())


def test_path_object_still_loads_once_and_reaches_the_real_process(tmp_path, monkeypatch):
    app = entry_fixture._write_fixture(tmp_path, "path-app.json", entry_fixture._fixture_payload())
    loads = []
    entry_fixture._load_spy(monkeypatch, loads)
    stop = entry_fixture._StopState(requested=True)
    result = entry_fixture._entry(app, stop)
    assert len(loads) == 1 and loads[0] is app
    assert (result.kind, result.reason) == (entry.proc.KIND_STOPPED, None)
