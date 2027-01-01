"""Both approved current files through checked serving on owned loopback."""

from contextlib import ExitStack
from dataclasses import fields, replace
import json
from pathlib import Path
import signal
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_online_serving_operator_supply as supply
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.private_policy_request import PolicyRequestAdmission
from slaif_raggedized_helper.query_embedding import ResidentQueryEncoder

import test_private_online_serving_gateway_current_file as gateway_file
import test_private_online_serving_launch as checked
import test_private_online_serving_rerank_current_file as rerank_file
from test_private_online_search_owner import _search_doc
from test_private_online_serving_launch import (  # noqa: F401
    declaration,
    prepared_launch,
    search_owner_world,
    short_titled_product,
)
from test_private_online_serving_operator_supply import (  # noqa: F401
    app_data,
    checked_supply,
    dual,
    lease_world,
)

launch = checked.launch
entry = launch.entry


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded journey reached a dormant owner")


def _approved_files(tmp_path, current, rerank):
    gateway_path = tmp_path / "gateway-current.json"
    rerank_path = tmp_path / "rerank-current.json"
    gateway_digest = gateway_file._write(
        gateway_path, gateway_file._wire(gateway_file._row(current)), mode=0o600,
    )
    rerank_digest = rerank_file._write(
        rerank_path, rerank_file._bytes(rerank_file._wire(rerank.worker, rerank.gate_evidence)),
    )
    return dict(
        gateway_current_path=str(gateway_path), expected_gateway_current_sha256=gateway_digest,
        rerank_current_path=str(rerank_path), expected_rerank_current_sha256=rerank_digest,
    )


def _observe_files(monkeypatch, files, end):
    reads = {}
    real_gateway = gateway_file.current_file.read_approved_serving_gateway_current
    real_rerank = rerank_file.current.read_approved_serving_rerank_current

    def observe(kind, read, path, digest, cutoff):
        assert kind not in reads
        assert path is files[f"{kind}_current_path"]
        assert digest is files[f"expected_{kind}_current_sha256"] and cutoff is end
        reads[kind] = read(path, digest, cutoff)
        return reads[kind]

    def gateway(path, digest, cutoff):
        return observe("gateway", real_gateway, path, digest, cutoff)

    def rerank(path, digest, cutoff):
        return observe("rerank", real_rerank, path, digest, cutoff)

    monkeypatch.setattr(gateway_file.current_file, "read_approved_serving_gateway_current", gateway)
    monkeypatch.setattr(rerank_file.current, "read_approved_serving_rerank_current", rerank)
    return reads


def _run(result):
    return supply.run_serving_operator_supply(result)


def _scoped_search():
    body = json.dumps(_search_doc(corpus_ids=["ctx"], product_version="1")).encode("utf-8")
    supplied = checked.search_fixture.serving.SUPPLIED
    return checked.entry_fixture._raw_head(
        "POST", "/v1/search",
        [(b"Host", b"synthetic-014"), (b"Authorization", b"Bearer " + supplied),
         (b"Content-Length", str(len(body)).encode("ascii"))],
    ) + body


def test_approved_current_files_launch_ready_scoped_search(
    search_owner_world, declaration, tmp_path, monkeypatch,  # noqa: F811
):
    fx = search_owner_world
    world = checked.search_fixture._world(tmp_path, monkeypatch, fx, "supply-journey")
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
        app = json.loads(Path(world["config_path"]).read_bytes())
        app["profiles"] = [profile.model_dump(mode="json") for profile in profiles.profiles]
        app["generator"]["route"]["base_url"] = "http://gateway.invalid/v1"
        profile = world["prepared"].profile.selection
        declaration.update(
            policy_root=world["reader"]._root, encoder_declaration=str(resident["enc_path"]),
            expected_snapshot_id=fx["final1"], expected_generation=1,
            query_profile=profile.query.name, rerank_profile=profile.rerank.name,
            supported_retrieval_modes=[checked.search_result.MODE_RERANKED],
        )
        paths = checked.operator_fixture._write_files(tmp_path / "approved", declaration, app)
        batch = checked.batch_fixture
        references = tuple(batch._reference(fx["d"], tmp_path, name)[0] for name in ("c", "a"))
        raw_batch = batch._wire(batch._document(references))
        selected, route = entry.pss.configured_online_selection(
            cfg.RaggedizedConfig.model_validate(app), world["observed"],
            profile.rerank.name, profile.query.name,
            code_scope=declaration["code_scope"], model_scope=declaration["model_scope"],
            runtime_scope=declaration["runtime_scope"],
        )
        supplied = supply.RerankAttachmentInputs(
            str(tmp_path / "private"), 15.0, manifest, worker, scope, gates,
            world["definition"], world["runtime"], world["prepared"].limit,
        )
        current = checked.entry_fixture._synthetic_current(selected, route)
        files = _approved_files(tmp_path, current, supplied)
        end = time.monotonic() + 28.0
        reads = _observe_files(monkeypatch, files, end)
        monkeypatch.setattr(GatewayGenerator, "_transport_instance", _unexpected)
        with monkeypatch.context() as preparation:
            preparation.setattr(entry.pse.ServingResidentEncoder, "acquire", _unexpected)
            preparation.setattr(launch.process.pol, "bootstrap_private_listener", _unexpected)
            preparation.setattr(type(world["client"]), "_socket_exchange", _unexpected)
            result = supply.prepare_serving_operator_supply(
                *paths, batch._leaf(tmp_path, raw_batch), batch._expected(raw_batch),
                startup_end=end, **checked._AUTHORITY, **files,
                gateway_count=checked.gateway_budget.GatewayTextCountDeclaration(
                    route.route_identity, selected.runtime_scope, "synthetic-tokenizer",
                    "synthetic-template", 512, 16_384, _unexpected,
                ),
                rerank=replace(supplied, worker=None, gate_evidence={}),
                count=2, budget=10_000, count_sequence=_unexpected, output_reserve=16,
                deadline_seconds=20.0,
            )
        assert type(result) is supply.PreparedServingOperatorSupply
        cleanup.callback(result.startup_rerank.client.close)
        assert list(reads) == ["gateway", "rerank"]
        assert result.startup_gateway.current is reads["gateway"]
        assert result.startup_rerank.worker is reads["rerank"].worker
        assert result.startup_rerank.gate_evidence is reads["rerank"].gate_evidence
        assert result.startup_rerank.serving_scope is scope
        assert result.startup_rerank.manifest is manifest

        holders = {name: getattr(result, name) for name in (
            "search_store_custody", "answer_store_custody", "span_store_custody",
        )}
        fixture = SimpleNamespace(
            prepared=result.prepared, gateway=result.startup_gateway, rerank=result.startup_rerank,
            fx=fx, world=world, holders=holders, cleanup=cleanup,
        )
        state = checked._observe_launch(
            fixture, monkeypatch, [*checked._status_requests(), _scoped_search()],
        )
        addresses = []
        bootstrap = launch.process.pol.bootstrap_private_listener

        def observe_listener(*args):
            listener = bootstrap(*args)
            addresses.append(listener.getsockname())
            return listener

        monkeypatch.setattr(launch.process.pol, "bootstrap_private_listener", observe_listener)
        readiness_calls = []
        client = result.startup_rerank.client
        read_ready = client._readiness_fixed_end

        def observe_ready(cutoff):
            assert cutoff is end
            observed = read_ready(cutoff)
            readiness_calls.append(observed)
            return observed

        monkeypatch.setattr(client, "_readiness_fixed_end", observe_ready)
        encodes, rechecks = [], []
        real_encode = ResidentQueryEncoder._encode_expected_identity_admitted
        real_recheck = PolicyRequestAdmission.recheck

        def observe_recheck(admission, *, deadline_ms):
            allowed = real_recheck(admission, deadline_ms=deadline_ms)
            rechecks.append((admission, allowed))
            return allowed

        def observe_encode(encoder, text, expected, admission):
            before = len(rechecks)
            encoded = real_encode(encoder, text, expected, admission)
            encodes.append((encoder, text, admission, before, len(rechecks)))
            return encoded

        monkeypatch.setattr(PolicyRequestAdmission, "recheck", observe_recheck)
        monkeypatch.setattr(ResidentQueryEncoder, "encode_query", _unexpected)
        monkeypatch.setattr(
            ResidentQueryEncoder, "_encode_expected_identity_admitted", observe_encode,
        )
        launch_calls = []
        real_launch = launch.run_private_serving_launch

        def observe_launch(prepared, **arguments):
            assert prepared is result.prepared
            omitted_fields = {"page_inventory", "page_store_custody", "scan_input"}
            assert result.page_inventory is result.page_store_custody is None
            assert result.scan_input is None
            assert omitted_fields.isdisjoint(arguments)
            expected = {field.name for field in fields(result)} - {"prepared"} - omitted_fields
            assert set(arguments) == expected
            for name in expected:
                assert arguments[name] is getattr(result, name)
            launch_calls.append(prepared)
            return real_launch(prepared, **arguments)

        monkeypatch.setattr(launch, "run_private_serving_launch", observe_launch)
        monkeypatch.setattr(launch, "prepare_private_serving_launch", _unexpected)
        monkeypatch.setattr(supply, "prepare_serving_operator_supply", _unexpected)
        outcome = _run(result)

        assert launch_calls == [result.prepared]
        assert (outcome.kind, outcome.reason) == (launch.process.KIND_STOPPED, None)
        assert outcome is state.entry_result
        checked._assert_cleanup(state, fixture)
        assert len(state.stop_checks) == 1
        (host, port), = addresses
        assert host == "127.0.0.1" and port > 0
        forwarded, = state.launch_entries
        for field in ("count", "budget", "count_sequence", "output_reserve", "deadline_seconds"):
            assert forwarded[field] is getattr(result, field)
        observed, = state.leases
        startup_pair, search_pair = state.pairs
        bundle = result.prepared.resources
        inventory = result.prepared.inventory
        assert startup_pair is bundle.startup_resources.resources.pair
        assert startup_pair.end is inventory.end is end
        assert observed.snapshot.ready and observed.snapshot.snapshot_id == inventory.snapshot_id
        assert bundle.startup_resources.resources.resident.encoder._state == "closed"
        assert bundle.slots._active == bundle.slots._answer_active == 0
        assert holders["search_store_custody"].pair is None
        assert not holders["search_store_custody"]._reservation.locked()
        checked._assert_pair_closed(search_pair)

        process_inputs = state.inst["process_kwargs"]
        ready, = readiness_calls
        assert ready.status == "warmed" and process_inputs["composition"].worker is ready
        assert process_inputs["composition"].client is client
        assert process_inputs["gateway"] is reads["gateway"].observation
        assert process_inputs["selection"].rerank_profile.name == profile.rerank.name
        assert process_inputs["selection"].query_profile.name == profile.query.name
        assert process_inputs["owners"] is inventory.owners
        assert process_inputs["support_plan"] is inventory
        assert process_inputs["revision_bindings"] is observed.revision_bindings
        ((handoff, admitted_id), leaf), = state.inst["leaf_calls"]
        _, request_id, request_end = state.accepted[2]
        assert admitted_id == request_id and handoff.end is request_end
        assert handoff.route_admission.request.corpus_ids == ("ctx",)
        assert handoff.route_admission.request.product_version == "1"
        assert leaf["store_roots"] is bundle.prepared.roots
        assert leaf["store_custody"] is holders["search_store_custody"]
        assert search_pair.end is leaf["end"] is request_end and request_end is not end
        (encoder, question, admission, before_encode, after_encode), = encodes
        assert encoder is bundle.startup_resources.resources.resident.encoder
        assert question == handoff.route_admission.request.question
        assert admission is handoff.route_admission.operation.admission
        assert admission._end is request_end
        assert before_encode > 0 and len(rechecks) > after_encode
        # The admitted tokenizer request and CPU forward each recheck before writing.
        assert rechecks[before_encode:after_encode] == [(admission, True)] * 2
        assert all(record is admission and allowed is True for record, allowed in rechecks)

        read_wire = checked.search_fixture._read_wire
        head_bytes = checked.entry_fixture._head_bytes
        response = checked.search_fixture.hpr
        health, ready_peer, search = state.inst["peers"]
        assert read_wire(health) == (head_bytes(200, response.CONTENT_STATUS, 5), b"alive")
        assert read_wire(ready_peer) == (head_bytes(200, response.CONTENT_STATUS, 5), b"ready")
        head, raw = read_wire(search)
        assert head == head_bytes(200, response.CONTENT_JSON, len(raw))
        document = json.loads(raw)
        assert (document["status"], document["request_id"], document["snapshot_id"]) == (
            "success", request_id, fx["final1"],
        )
        assert document["retrieval_mode"] == checked.search_result.MODE_RERANKED
        assert document["degraded"] is False
        assert [(hit["document_id"], hit["rerank_score"]) for hit in document["hits"]] == [
            ("a", 0.5), ("c", 0.25),
        ]
        work, = world["collaborator"].starts
        assert work.wire.request_id == request_id
        assert set(world["transport"].results(checked.OWNER)) == {request_id}
        assert world["transport"].live_operations() == ()


@pytest.mark.parametrize("changed", ["gateway", "rerank"])
def test_changed_current_file_refuses_before_serving(
    checked_supply, changed, tmp_path, monkeypatch, capsys, caplog,  # noqa: F811
):
    fixture = checked_supply
    supplied = fixture.inputs["rerank"]
    files = _approved_files(tmp_path, fixture.inputs["gateway_current"], supplied)
    path = Path(files[f"{changed}_current_path"])
    # The file keeps the same JSON value while its approved byte identity changes.
    with path.open("ab") as stream:
        stream.write(b"\n")
    end = time.monotonic() + 28.0
    reads = _observe_files(monkeypatch, files, end)
    prepared_calls = []
    real_prepare = launch.prepare_private_serving_launch

    def observe_preparation(*paths, startup_end, **authority):
        assert startup_end is end
        for name in ("grants", "restrictions", "policy_observation"):
            assert authority[name] is fixture.inputs[name]
        prepared = real_prepare(*paths, startup_end=startup_end, **authority)
        assert type(prepared) is launch.PreparedPrivateServingLaunch
        assert prepared.inventory.end is end
        prepared_calls.append(prepared)
        return prepared

    monkeypatch.setattr(launch, "prepare_private_serving_launch", observe_preparation)
    monkeypatch.setattr(launch, "run_private_serving_launch", _unexpected)
    monkeypatch.setattr(supply, "resolve_secret_reference", _unexpected)
    monkeypatch.setattr(supply.gateway_budget, "prepare_serving_gateway_budget", _unexpected)
    monkeypatch.setattr(supply.attachment, "prepare_serving_rerank_attachment", _unexpected)
    monkeypatch.setattr(GatewayGenerator, "_transport_instance", _unexpected)
    decoder = gateway_file.current_file if changed == "gateway" else rerank_file.current
    monkeypatch.setattr(decoder, "_decode", _unexpected)
    result = supply.prepare_serving_operator_supply(
        *fixture.paths, fixture.digest, startup_end=end, **files,
        **(fixture.inputs | {
            "gateway_current": None, "rerank": replace(supplied, worker=None, gate_evidence={}),
        }),
    )

    assert result == checked._fixed_setup()
    assert repr(result) == "PrivateServingEntryOutcome(<redacted>)"
    assert _run(result) is result
    prepared, = prepared_calls
    resources = prepared.resources.startup_resources.resources
    assert resources.resident.end is resources.pair.end is end
    assert resources.resident.encoder is resources.pair.original is resources.pair.derived is None
    assert not resources.resident._claimed and not resources.pair._claimed
    assert list(reads) == (["gateway"] if changed == "gateway" else ["gateway", "rerank"])
    assert reads[changed] is None
    if changed == "rerank":
        assert type(reads["gateway"]) is supply.ServingGatewayEvidence
    assert capsys.readouterr() == ("", "")
    assert not caplog.records


class _ForeignSupply(supply.PreparedServingOperatorSupply):
    pass


class _ForeignRefusal(entry.PrivateServingEntryOutcome):
    pass


class _UnreadableSupply:
    def __getattr__(self, _name):
        _unexpected()

    def __repr__(self):
        _unexpected()


@pytest.mark.parametrize("value", [
    None, {"prepared": None}, _UnreadableSupply(),
    object.__new__(_ForeignSupply), object.__new__(_ForeignRefusal),
    object.__new__(entry.PrivateServingEntryOutcome),
], ids=["absent", "mapping", "foreign", "supply-subclass", "refusal-subclass", "partial-refusal"])
def test_invalid_outer_supply_refuses_without_dispatch(value, monkeypatch, capsys, caplog):
    monkeypatch.setattr(launch, "run_private_serving_launch", _unexpected)
    outcome = _run(value)
    assert outcome == checked._fixed_setup() and outcome is not value
    assert repr(outcome) == "PrivateServingEntryOutcome(<redacted>)"
    assert capsys.readouterr() == ("", "")
    assert not caplog.records


@pytest.mark.parametrize(("field", "value"), [
    ("span_store_custody", None), ("count", True), ("budget", 0), ("count_sequence", None),
    ("output_reserve", False), ("deadline_seconds", float("inf")),
], ids=["missing-holder", "count", "budget", "counter", "reserve", "deadline"])
def test_incomplete_supply_refuses_without_dispatch(field, value, monkeypatch):
    result = supply.PreparedServingOperatorSupply(
        prepared=None, startup_gateway=None, startup_rerank=None,
        search_store_custody=None, answer_store_custody=None, span_store_custody=None,
        count=2, budget=10_000, count_sequence=_unexpected,
        output_reserve=16, deadline_seconds=20.0,
    )
    if field == "span_store_custody":
        object.__delattr__(result, field)
    else:
        result = replace(result, **{field: value})
    monkeypatch.setattr(launch, "run_private_serving_launch", _unexpected)
    assert _run(result) == checked._fixed_setup()
    assert repr(result) == "PreparedServingOperatorSupply(<redacted>)"


def test_supply_interruption_preserves_pending_cleanup(prepared_launch, monkeypatch):  # noqa: F811
    fixture = prepared_launch
    result = supply.PreparedServingOperatorSupply(
        prepared=fixture.prepared, startup_gateway=fixture.gateway, startup_rerank=fixture.rerank,
        count=2, budget=10_000, count_sequence=_unexpected,
        output_reserve=16, deadline_seconds=20.0, **fixture.holders,
    )
    startup = result.prepared.resources.startup_resources.resources
    client = result.startup_rerank.client
    monkeypatch.setattr(client, "close", _unexpected)
    with monkeypatch.context() as refused:
        refused.setattr(launch.stop, "serving_stop_scope", _unexpected)
        refused.setattr(entry, "serve_private_serving_entry", _unexpected)
        assert _run(replace(result, span_store_custody=None)) == checked._fixed_setup()
        assert not startup.resident._claimed and not startup.pair._claimed
        assert all(holder.pair is None for holder in fixture.holders.values())

    state = checked._observe_launch(fixture, monkeypatch, [_scoped_search()], "interrupted")
    state.hold_pending = True
    with pytest.raises(KeyboardInterrupt) as caught:
        _run(result)

    assert caught.value is state.fault
    checked._assert_cleanup(state, fixture, state.fault)
    assert state.restore_attempts == [signal.SIGTERM, signal.SIGINT]
    assert not state.stop_checks and checked.entry_fixture._read_all(state.inst["peers"][0]) == b""
    startup_pair, pending = state.pairs
    assert startup_pair is startup.pair
    checked._assert_pair_closed(startup_pair)
    assert startup.resident.encoder._state == "closed"
    holder = result.search_store_custody
    assert holder.pair is pending and pending.end is state.accepted[0][2]
    assert pending.original._closed and not pending.derived._closed and pending.derived._owner.fds
    assert result.prepared.resources.slots._active == 0 and not holder._reservation.locked()
    assert result.startup_rerank.client is client
    state.retry_if_held()
    assert holder.pair is None
    checked._assert_pair_closed(pending)

    trace = caught.value.__traceback__
    while trace is not None and trace.tb_frame.f_code.co_name != "run_serving_operator_supply":
        trace = trace.tb_next
    assert trace is not None
    for field in ("result", "prepared", "arguments"):
        assert trace.tb_frame.f_locals[field] is None
