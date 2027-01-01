"""One checked private plan through an owned loopback search and quiescent release.

The plan, file owners, job inventory, serving route, and release are real. The
existing disposable world supplies synthetic current facts and model boundaries.
This proof covers scoped search and caller-owned cleanup for one serving turn.
"""

from contextlib import ExitStack
from dataclasses import replace
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper.config import RaggedizedConfig
from slaif_raggedized_helper import private_online_serving_plan_supply as plan_supply
from slaif_raggedized_helper import private_online_serving_supply_lifetime as lifetime
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator

import test_private_online_serving_annotation_authority as authority
import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    declaration,
    search_owner_world,
    short_titled_product,
)
from test_private_online_serving_plan import _wire, _write
from test_private_online_serving_plan_supply import _STAGES, _SUPPLY_STAGES, _track
from test_private_online_serving_rerank_declaration import _wire_declaration
from test_private_online_serving_supply_journey import _approved_files, _scoped_search

launch = checked.launch
operator = plan_supply.supply
Outcome = lifetime.ServingSupplyLifetimeOutcome
_SUPPLIED_INPUT = "synthetic-configured-input"


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded plan journey reached a dormant operation")


@pytest.fixture
def journey(search_owner_world, declaration, tmp_path, monkeypatch):  # noqa: F811
    fx = search_owner_world
    world = checked.search_fixture._world(tmp_path, monkeypatch, fx, "plan-journey")
    with ExitStack() as cleanup:
        cleanup.callback(world["transport"].close)
        cleanup.callback(world["client"].close)
        resident_root = tmp_path / "resident"
        resident_root.mkdir(mode=0o700)
        resident = checked.encoder_fixture._serving_world(
            resident_root, monkeypatch, tokenizer_path=fx["d"]["defs"][1].artifact,
            native_runtime=fx["d"]["runtime"],
        )
        profiles, manifest, worker, scope, gates = checked._profile_inputs(
            world["prepared"].worker.tokenizer_fingerprint,
        )
        worker = replace(worker, epoch=world["observed"].policy_epoch)
        application = json.loads(Path(world["config_path"]).read_bytes())
        application["profiles"] = [p.model_dump(mode="json") for p in profiles.profiles]
        approved = tmp_path / "plan"
        approved.mkdir(mode=0o700)
        selected_input = approved / "configured-input"
        _write(selected_input, (_SUPPLIED_INPUT + "\n").encode())
        application["generator"]["api_key_ref"] = "selected"
        application["secrets"] = {
            "selected": {"kind": "file", "name": str(selected_input)},
        }
        profile = world["prepared"].profile.selection
        declaration.update(
            policy_root=world["reader"]._root, encoder_declaration=str(resident["enc_path"]),
            expected_snapshot_id=fx["final1"], expected_generation=1,
            query_profile=profile.query.name, rerank_profile=profile.rerank.name,
            supported_retrieval_modes=[checked.search_result.MODE_RERANKED],
        )
        declaration_path, config_path = checked.operator_fixture._write_files(
            tmp_path / "approved", declaration, application,
        )
        batch = checked.batch_fixture
        references = tuple(batch._reference(fx["d"], tmp_path, name)[0] for name in ("c", "a"))
        raw_batch = batch._wire(batch._document(references))
        selected, route = checked.entry.pss.configured_online_selection(
            RaggedizedConfig.model_validate(application), world["observed"],
            profile.rerank.name, profile.query.name,
            code_scope=declaration["code_scope"], model_scope=declaration["model_scope"],
            runtime_scope=declaration["runtime_scope"],
        )
        rerank = dict(
            private_root=str(tmp_path / "private"), client_exchange_cap=15.0,
            manifest=manifest, serving_scope=scope, definition=world["definition"],
            runtime=world["runtime"], limit=world["prepared"].limit,
        )
        rerank_path = approved / "rerank.json"
        current = checked.entry_fixture._synthetic_current(selected, route)
        current_files = _approved_files(
            approved, current, SimpleNamespace(worker=worker, gate_evidence=gates),
        )
        annotation_path, annotation_pin = authority._approved_file(
            tmp_path, authority._wire(authority._document()),
        )
        row = dict(
            schema=1, declaration_path=declaration_path, config_path=config_path,
            batch={"path": batch._leaf(tmp_path, raw_batch), "sha256": batch._expected(raw_batch)},
            annotation={"path": annotation_path, "sha256": annotation_pin},
            rerank={"path": str(rerank_path),
                    "sha256": _write(rerank_path, _wire(_wire_declaration(rerank)))},
            count=2, budget=496, output_reserve=16, deadline_ms=20_000,
        )
        for name in ("gateway_current", "rerank_current"):
            row[name] = {
                "path": current_files[f"{name}_path"],
                "sha256": current_files[f"expected_{name}_sha256"],
            }
        path = approved / "launch.json"
        pin = _write(path, _wire(row))
        gateway_count = checked.gateway_budget.GatewayTextCountDeclaration(
            route.route_identity, selected.runtime_scope, "synthetic-tokenizer",
            "synthetic-template", 512, 16_384, _unexpected,
        )
        monkeypatch.setattr(GatewayGenerator, "generate_guarded", _unexpected)
        monkeypatch.setattr(GatewayGenerator, "_transport_instance", _unexpected)
        yield SimpleNamespace(
            path=str(path), pin=pin, row=row, gateway_count=gateway_count,
            references=references, fx=fx, world=world, cleanup=cleanup,
        )


def _prepare(journey, monkeypatch, end, calls, returned):
    def before(label, args, kwargs):
        if label == "plan":
            assert args == (journey.path, journey.pin, end)
        elif label in ("annotation", "rerank", "batch", "gateway_current", "rerank_current"):
            ref = journey.row[label]
            assert args == (ref["path"], ref["sha256"], end)
        else:
            return
        assert args[-1] is end

    def after(label, result):
        assert label not in returned
        returned[label] = result

    with monkeypatch.context() as preparation:
        preparation.setattr(launch.process.pol, "bootstrap_private_listener", _unexpected)
        preparation.setattr(launch.stores.ExistingStorePair, "acquire", _unexpected)
        preparation.setattr(checked.entry.pse.ServingResidentEncoder, "acquire", _unexpected)
        _track(preparation, (*_STAGES, *_SUPPLY_STAGES), calls, before=before, after=after)
        return plan_supply.prepare_approved_serving_supply(
            journey.path, journey.pin, startup_end=end, gateway_count=journey.gateway_count,
            count_sequence=_unexpected,
        )


def _assert_search_response(journey, state, request_id):
    peer, = state.inst["peers"]
    head, body = checked.search_fixture._read_wire(peer)
    assert head == checked.entry_fixture._head_bytes(
        200, checked.search_fixture.hpr.CONTENT_JSON, len(body),
    )
    document = json.loads(body)
    assert (document["status"], document["request_id"], document["snapshot_id"]) == (
        "success", request_id, journey.fx["final1"],
    )
    assert document["retrieval_mode"] == checked.search_result.MODE_RERANKED
    assert document["degraded"] is False
    data = journey.fx["d"]
    expected = []
    for name in ("a", "c"):
        revision = data["journeys"][name]["rev_a"]
        assert revision.source.corpus == "ctx" and revision.source.version == "1"
        expected.append((name, revision.revision_id, data["targets"][name].chunk_id))
    assert [(hit["document_id"], hit["document_revision"], hit["chunk_id"])
            for hit in document["hits"]] == expected
    assert [hit["rerank_score"] for hit in document["hits"]] == [0.5, 0.25]
    for hit in document["hits"]:
        blocks = {b.block_id: b for b in data["journeys"][hit["document_id"]]["blocks"]}
        assert hit["excerpt"] == "".join(
            blocks[span["block_id"]].text[span["start"]:span["end"]] for span in hit["source_spans"]
        )


@pytest.mark.parametrize("case", ["ready", "pending"])
def test_checked_plan_serves_once_then_reconciles_its_own_supply(journey, monkeypatch, case):
    end = time.monotonic() + 28.0
    stages, prepared_at = [], {}
    supply = _prepare(journey, monkeypatch, end, stages, prepared_at)
    assert stages == [
        "plan", "annotation", "rerank", "supply", "batch", "gateway_current", "rerank_current",
        "configured", "attachment",
    ]
    assert type(supply) is operator.PreparedServingOperatorSupply
    assert supply is prepared_at["supply"]
    journey.cleanup.callback(supply.startup_rerank.client.close)
    assert supply.startup_gateway.current is prepared_at["gateway_current"]
    assert supply.startup_gateway.api_key == prepared_at["configured"].value == _SUPPLIED_INPUT
    assert supply.startup_rerank is prepared_at["attachment"]
    assert supply.startup_rerank.worker is prepared_at["rerank_current"].worker
    assert supply.startup_rerank.gate_evidence is prepared_at["rerank_current"].gate_evidence
    assert (supply.count, supply.budget, supply.output_reserve, supply.deadline_seconds) == (
        2, 496, 16, 20.0,
    )
    prepared = supply.prepared
    assert prepared.policy_observation._approved is prepared_at["annotation"]
    assert prepared.policy_observation._end is end
    assert prepared.inventory.end is prepared.resources.prepared.startup_end is end
    assert tuple(owner.chunk_id for owner in prepared.inventory.owners) == tuple(
        reference.chunk_id for reference in journey.references
    )
    resources = prepared.resources.startup_resources.resources
    assert resources.resident.encoder is resources.pair.original is resources.pair.derived is None
    assert not resources.resident._claimed and not resources.pair._claimed
    holders = {name: getattr(supply, name) for name in (
        "search_store_custody", "answer_store_custody", "span_store_custody",
    )}
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in holders.values())
    fixture = SimpleNamespace(
        prepared=prepared, gateway=supply.startup_gateway, rerank=supply.startup_rerank,
        holders=holders, world=journey.world, fx=journey.fx, cleanup=journey.cleanup,
    )
    state = checked._observe_launch(fixture, monkeypatch, [_scoped_search()], case)
    caller_calls, release_results, addresses = [], [], []
    run = lifetime.run_serving_operator_supply
    release = lifetime.release_serving_operator_supply
    bootstrap = launch.process.pol.bootstrap_private_listener

    def observe_listener(*args):
        listener = bootstrap(*args)
        addresses.append(listener.getsockname())
        return listener

    def run_once(original):
        assert original is supply
        caller_calls.append("run")
        try:
            return run(original)
        finally:
            caller_calls.append("unwound")

    def release_original(original):
        assert original is supply
        caller_calls.append("release")
        checked._assert_cleanup(state, fixture)
        result = release(original)
        release_results.append(result)
        return result

    monkeypatch.setattr(launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(lifetime, "run_serving_operator_supply", run_once)
    monkeypatch.setattr(lifetime, "release_serving_operator_supply", release_original)
    monkeypatch.setattr(plan_supply, "prepare_approved_serving_supply", _unexpected)
    monkeypatch.setattr(operator, "prepare_serving_operator_supply", _unexpected)
    expected = Outcome.CLEAN_STOP if case == "ready" else Outcome.CLEANUP_UNCONFIRMED
    assert lifetime.run_and_release_serving_supply(supply) is expected
    assert caller_calls == ["run", "unwound", "release"]
    assert len(release_results) == 1 and release_results[0] is (case == "ready")

    checked._assert_cleanup(state, fixture)
    assert len(state.stop_checks) == len(state.leases) == 1
    assert (state.entry_result.kind, state.entry_result.reason) == (
        launch.process.KIND_STOPPED, None,
    )
    (host, port), = addresses
    assert host == "127.0.0.1" and port > 0
    startup_pair, search_pair = state.pairs
    assert startup_pair is resources.pair and startup_pair.end is end
    checked._assert_pair_closed(startup_pair)
    assert resources.resident.encoder._state == "closed"
    assert prepared.resources.slots._active == prepared.resources.slots._answer_active == 0
    _, request_id, operation_end = state.accepted[0]
    assert len(state.accepted) == 1 and operation_end is not end
    ((handoff, admitted_id), leaf), = state.inst["leaf_calls"]
    assert admitted_id == request_id
    assert handoff.end is leaf["end"] is search_pair.end is operation_end
    assert handoff.route_admission.request.corpus_ids == ("ctx",)
    assert handoff.route_admission.request.product_version == "1"
    assert leaf["owners"] is prepared.inventory.owners
    assert leaf["store_roots"] is prepared.resources.prepared.roots
    assert leaf["policy_observation"]._approved is prepared_at["annotation"]
    assert leaf["policy_observation"]._end is operation_end
    holder = supply.search_store_custody
    assert leaf["store_custody"] is holder and not holder._reservation.locked()
    work, = journey.world["collaborator"].starts
    assert work.wire.request_id == request_id
    assert set(journey.world["transport"].results(checked.OWNER)) == {request_id}
    assert journey.world["transport"].live_operations() == ()

    if case == "pending":
        assert holder.pair is search_pair
        assert search_pair.original._closed and not search_pair.derived._closed
        assert search_pair.derived._owner.fds
        peer, = state.inst["peers"]
        assert checked.search_fixture._read_wire(peer) == checked.search_fixture._refusal_wire(
            500, "route-internal", "internal route failure", request_id,
        )
        # The fault-injection fixture now allows the caller's quiescent reconciliation.
        state.hold_pending = False
        monkeypatch.setattr(lifetime, "run_serving_operator_supply", _unexpected)
        monkeypatch.setattr(launch.process.pol, "bootstrap_private_listener", _unexpected)
        assert release_original(supply) is True
        assert caller_calls == ["run", "unwound", "release", "release"]
        assert release_results == [False, True]
        assert len(state.pairs) == 2 and len(state.accepted) == len(state.inst["leaf_calls"]) == 1
    else:
        _assert_search_response(journey, state, request_id)
    checked._assert_pair_closed(search_pair)
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in holders.values())


def test_changed_pinned_current_refuses_before_serving(journey, monkeypatch):
    # The disposable file keeps its JSON value while its approved byte identity changes.
    current = Path(journey.row["rerank_current"]["path"])
    with current.open("ab") as stream:
        stream.write(b"\n")
    end = time.monotonic() + 28.0
    stages, prepared_at = [], {}
    monkeypatch.setattr(launch.process.pol, "bootstrap_private_listener", _unexpected)
    monkeypatch.setattr(lifetime, "run_serving_operator_supply", _unexpected)
    monkeypatch.setattr(lifetime, "release_serving_operator_supply", _unexpected)
    monkeypatch.setattr(operator, "resolve_secret_reference", _unexpected)
    monkeypatch.setattr(operator.attachment, "prepare_serving_rerank_attachment", _unexpected)
    refused = _prepare(journey, monkeypatch, end, stages, prepared_at)
    assert refused == checked._fixed_setup()
    assert stages == [
        "plan", "annotation", "rerank", "supply", "batch", "gateway_current", "rerank_current",
    ]
    assert prepared_at["gateway_current"] is not None
    assert prepared_at["rerank_current"] is None
    assert lifetime.run_and_release_serving_supply(refused) is Outcome.REFUSED
    assert journey.world["collaborator"].starts == []
