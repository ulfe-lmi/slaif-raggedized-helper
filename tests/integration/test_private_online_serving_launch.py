"""Checked files through the genuine private launcher and a cooperative stop."""

from contextlib import ExitStack, contextmanager
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import signal
import socket
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import (
    private_online_search_result as search_result,
    private_online_serving_gateway_budget as gateway_budget,
    private_online_serving_launch as launch,
    private_online_serving_rerank_attachment as attachment,
    private_online_serving_stores as stores,
)

import test_gateway_rendered_budget_witness as gateway_fixture
import test_private_online_answer_route as answer_fixture
import test_private_online_followup_clarification as followup_fixture
import test_private_online_request_bound_support as checked_fixture
import test_private_online_serving_configured_answer_and_span_custody as span_fixture
import test_private_online_serving_configured_search_custody as search_fixture
import test_private_online_serving_configured_source_views as source_fixture
import test_private_online_serving_encoder as encoder_fixture
import test_private_online_serving_entry as entry_fixture
import test_private_online_serving_job_batch_file as batch_fixture
import test_private_online_serving_operator_resources as operator_fixture
from test_evidence_original_support import support_world  # noqa: F401
from test_private_evidence_retained_fixture import retained_proof_world  # noqa: F401
from test_private_online_search_owner import (  # noqa: F401
    search_owner_world,
    short_titled_product,
)
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
from test_private_online_serving_operator_resources import approved_files  # noqa: F401
from test_rerank_normal_composition import OWNER, _profile_inputs

entry = launch.entry
connection = entry_fixture.conn
_SIGNALS = (signal.SIGINT, signal.SIGTERM)
_AUTHORITY = dict(
    grants=batch_fixture.GRANTS_OK, restrictions=batch_fixture.RESTRICTIONS,
    template_id=batch_fixture.TEMPLATE_ID, policy=batch_fixture.POLICY,
    policy_observation=lambda: batch_fixture.POLICY,
)


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unavailable owner")


def _fixed_setup():
    return entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)


def _holders():
    return dict(
        search_store_custody=stores.SearchStoreCustody(),
        answer_store_custody=stores.AnswerStoreCustody(),
        span_store_custody=stores.RetainedSpanStoreCustody(),
    )


def _run(prepared, gateway, rerank, holders):
    return launch.run_private_serving_launch(
        prepared, startup_gateway=gateway, startup_rerank=rerank,
        count=2, budget=10_000, count_sequence=len, output_reserve=16, deadline_seconds=20.0,
        **holders,
    )


@pytest.fixture
def prepared_launch(request, search_owner_world, declaration, tmp_path, monkeypatch):  # noqa: F811
    fx = search_owner_world
    world = search_fixture._world(tmp_path, monkeypatch, fx, "private-launch")
    with ExitStack() as cleanup:
        cleanup.callback(world["transport"].close)
        cleanup.callback(world["client"].close)
        resident_root = tmp_path / "resident"
        resident_root.mkdir(mode=0o700)
        resident = encoder_fixture._serving_world(
            resident_root, monkeypatch, tokenizer_path=fx["d"]["defs"][1].artifact,
            native_runtime=fx["d"]["runtime"],
        )
        fingerprint = world["prepared"].worker.tokenizer_fingerprint
        profile_config, manifest, worker, scope, facts = _profile_inputs(fingerprint)
        worker = replace(worker, epoch=world["observed"].policy_epoch)
        payload = json.loads(Path(world["config_path"]).read_bytes())
        payload["profiles"] = [p.model_dump(mode="json") for p in profile_config.profiles]
        selection = world["prepared"].profile.selection
        startup = entry_fixture._startup(
            query_profile=selection.query.name, rerank_profile=selection.rerank.name,
        )
        modes = getattr(request, "param", sorted(search_fixture.serving.MODES))
        declaration.update(
            policy_root=world["reader"]._root, encoder_declaration=str(resident["enc_path"]),
            expected_snapshot_id=fx["final1"], expected_generation=1,
            query_profile=startup.query_profile, rerank_profile=startup.rerank_profile,
            code_scope=startup.code_scope, model_scope=startup.model_scope,
            runtime_scope=startup.runtime_scope,
            supported_retrieval_modes=modes,
            supported_response_languages=sorted(search_fixture.serving.LANGUAGES),
        )
        declarations = operator_fixture._write_files(tmp_path / "approved", declaration, payload)
        named = tuple(batch_fixture._reference(fx["d"], tmp_path, name) for name in ("c", "a"))
        approved = tuple(row for row, _ in named)
        raw_batch = batch_fixture._wire(batch_fixture._document(approved))
        batch = batch_fixture._leaf(tmp_path, raw_batch)
        digest = batch_fixture._expected(raw_batch)

        file_calls = []
        real_declaration = operator_fixture.checked_file.read_serving_declaration
        real_load = entry_fixture.cfg.load_config
        real_batch = launch.batch_file.read_approved_serving_job_batch
        real_inventory = launch.job_inputs.prepare_serving_job_inventory

        def read_declaration(path, end):
            assert path is declarations[0] and end is startup_end
            file_calls.append(("declaration", path))
            return real_declaration(path, end)

        def load(path):
            app = real_load(path)
            file_calls.append(("application", path, app))
            return app

        def read_batch(path, expected, end):
            assert path == batch and expected == digest and end is startup_end
            references = real_batch(path, expected, end)
            assert type(references) is tuple and references == approved
            file_calls.append(("batch", path, references))
            return references

        def prepare_inventory(prepared, references, **kwargs):
            assert prepared.startup_end is startup_end and references is file_calls[-1][2]
            assert prepared.config is file_calls[1][2]
            result = real_inventory(prepared, references, **kwargs)
            file_calls.append(("inventory", result))
            return result

        startup_end = time.monotonic() + 28.0
        with monkeypatch.context() as setup:
            setup.setattr(entry.pse.ServingResidentEncoder, "acquire", _unexpected)
            setup.setattr(entry_fixture.pol, "bootstrap_private_listener", _unexpected)
            setup.setattr(
                operator_fixture.checked_file, "read_serving_declaration", read_declaration,
            )
            setup.setattr(entry_fixture.cfg, "load_config", load)
            setup.setattr(launch.batch_file, "read_approved_serving_job_batch", read_batch)
            setup.setattr(launch.job_inputs, "prepare_serving_job_inventory", prepare_inventory)
            prepared = launch.prepare_private_serving_launch(
                *declarations, batch, digest, startup_end=startup_end, **_AUTHORITY,
            )
        assert type(prepared) is launch.PreparedPrivateServingLaunch
        bundle, inventory = prepared.resources, prepared.inventory
        assert [row[0] for row in file_calls] == [
            "declaration", "application", "batch", "inventory",
        ]
        assert file_calls[1][1] == declarations[1] and file_calls[1][2] is bundle.prepared.config
        assert inventory is file_calls[3][1] and inventory.end is bundle.prepared.startup_end
        assert inventory.end is startup_end
        assert tuple(row.chunk_id for row in inventory.owners) == tuple(
            row.chunk_id for row in approved
        )
        resident_owner = bundle.startup_resources.resources
        assert resident_owner.resident.encoder is None and not resident_owner.resident._claimed
        assert not resident_owner.pair._claimed
        # The bounded files remain independently owned after preparation.
        assert Path(batch).read_bytes() == raw_batch
        Path(declarations[1]).write_text("{", encoding="utf-8")

        app = bundle.prepared.config
        selected, route = entry.pss.configured_online_selection(
            app, world["observed"], startup.rerank_profile, startup.query_profile,
            code_scope=startup.code_scope, model_scope=startup.model_scope,
            runtime_scope=startup.runtime_scope,
        )
        budget = gateway_budget.prepare_serving_gateway_budget(
            app.generator, selected.runtime_scope,
            gateway_budget.GatewayTextCountDeclaration(
                route.route_identity, selected.runtime_scope, "synthetic-tokenizer",
                "synthetic-template", 512, 16_384, _unexpected,
            ),
            end=startup_end,
        )
        gateway = entry.PrivateServingStartupGateway(
            entry_fixture._synthetic_current(selected, route), budget,
        )
        rerank = attachment.prepare_serving_rerank_attachment(
            str(tmp_path / "private"), end=startup_end, client_exchange_cap=15.0,
            manifest=manifest, worker=worker, serving_scope=scope, gate_evidence=facts,
            definition=world["definition"], runtime=world["runtime"],
            limit=world["prepared"].limit,
        )
        cleanup.callback(rerank.client.close)
        yield SimpleNamespace(
            prepared=prepared, gateway=gateway, rerank=rerank, fx=fx, world=world,
            holders=_holders(), files=declarations, cleanup=cleanup,
        )


def _assert_pair_closed(pair):
    assert pair.original._closed and pair.derived._closed
    assert pair.original._owner.fds == pair.derived._owner.fds == set()


def _observe_launch(fixture, monkeypatch, queue, case="ready"):
    bundle = fixture.prepared.resources
    app = bundle.prepared
    inventory = fixture.prepared.inventory
    startup = bundle.startup_resources.resources
    search_custody = fixture.holders["search_store_custody"]
    inst = search_fixture._instrument(
        monkeypatch, fixture.world, fixture.fx, search_custody, queue, trace_closes=False,
    )
    fixture.cleanup.callback(search_fixture._closed_peers, inst["peers"])
    state = SimpleNamespace(
        inst=inst, pairs=[], accepted=[], leases=[], closes=[], launch_entries=[], stop_checks=[],
        dispositions=tuple(signal.getsignal(number) for number in _SIGNALS),
        fault=KeyboardInterrupt("bounded accepted delivery interruption"),
        restore_fault=SystemExit("bounded stop restoration interruption"),
        restore_attempts=[], interrupting=False, hold_pending=case == "pending",
    )
    real_scope = launch.stop.serving_stop_scope
    real_entry = entry.serve_private_serving_entry
    real_lease = entry.startup_lease._lease_startup_source_bindings
    real_acquire = stores.ExistingStorePair.acquire
    real_derived_close = stores._DerivedStore.close
    real_turn = entry_fixture.turn.serve_private_serving_turn
    real_connection = connection.serve_online_serving_connection
    real_delivery = connection.phrd.deliver_staged_http_response
    real_close = launch.process._close_listener_once
    real_signal = signal.signal

    @contextmanager
    def scope():
        with real_scope() as requested:
            state.requested = requested
            assert not requested()
            yield requested

    def configured_entry(**kwargs):
        assert kwargs["config_path"] is bundle and kwargs["stop_requested"] is state.requested
        assert kwargs["owners"] is inventory.owners and kwargs["support_plan"] is inventory
        assert kwargs["annotation_owner"] is None
        assert kwargs["startup_selection"] is bundle.startup_selection
        assert kwargs["startup_resources"] is bundle.startup_resources
        assert kwargs["reader"] is bundle.reader and kwargs["slots"] is bundle.slots
        assert kwargs["store_root"] is app.roots.snapshots
        assert kwargs["startup_gateway"] is fixture.gateway
        assert kwargs["startup_rerank"] is fixture.rerank
        assert kwargs["store_custody"] is search_custody
        assert kwargs["answer_store_custody"] is fixture.holders["answer_store_custody"]
        assert kwargs["span_store_custody"] is fixture.holders["span_store_custody"]
        for field in ("grants", "restrictions", "template_id", "policy", "policy_observation"):
            assert kwargs[field] is getattr(fixture.prepared, field)
        state.launch_entries.append(kwargs)
        result = real_entry(**kwargs)
        state.entry_result = result
        return result

    def lease(*args, **kwargs):
        pair, originals, derived, reader, snapshot, generation, root, encoder = args
        assert pair is startup.pair and pair.end is startup.resident.end is app.startup_end
        assert pair.end is inventory.end and encoder is startup.resident.encoder
        assert originals is app.roots.originals and derived is app.roots.derived
        assert root is app.roots.snapshots and reader is bundle.reader
        assert (snapshot, generation) == (inventory.snapshot_id, inventory.generation)
        assert kwargs["owners"] is inventory.owners
        result = real_lease(*args, **kwargs)
        _assert_pair_closed(pair)
        state.leases.append(result)
        return result

    def acquire(pair, originals, derived):
        assert originals is app.roots.originals and derived is app.roots.derived
        if pair is startup.pair:
            assert pair.end is app.startup_end
        else:
            assert search_custody.pair is pair and pair.end is state.accepted[-1][2]
            assert bundle.slots._active == 1
        state.pairs.append(pair)
        return real_acquire(pair, originals, derived)

    def close_derived(owner):
        pair = search_custody.pair
        if state.hold_pending and pair is not None and owner is pair.derived:
            with owner._read_guard:
                return real_derived_close(owner)
        return real_derived_close(owner)

    def connected(stream, **kwargs):
        state.accepted.append((stream, kwargs["request_id"], kwargs["end"]))
        return real_connection(stream, **kwargs)

    def deliver(staged, stream, *, end, send_chunk_bytes):
        accepted, _, accepted_end = state.accepted[-1]
        assert accepted is stream and accepted_end is end
        if case == "interrupted":
            state.interrupting = True
            raise state.fault
        if case == "ready" and inst["leaf_calls"] and inst["leaf_calls"][-1][1]["end"] is end:
            assert staged.status == 200 and search_custody.pair is None
            assert bundle.slots._active == 0
            assert len(state.pairs) == 1 + len(inst["leaf_calls"]) and state.pairs[-1].end is end
            _assert_pair_closed(state.pairs[-1])
        return real_delivery(staged, stream, end=end, send_chunk_bytes=send_chunk_bytes)

    def turn(listener, **kwargs):
        assert not state.requested()
        outcome = real_turn(listener, **kwargs)
        assert outcome.connection.kind == connection.KIND_COMPLETE
        if inst["stop"].requested:
            # The serving main thread owns the actual local disposition.
            assert signal.getsignal(signal.SIGTERM) is not state.dispositions[1]
            signal.raise_signal(signal.SIGTERM)
            assert state.requested()
            state.stop_checks.append(outcome)
        return outcome

    def close(listener, primary):
        state.closes.append((listener, primary))
        return real_close(listener, primary)

    def signal_change(signum, disposition):
        old = real_signal(signum, disposition)
        if state.interrupting and disposition is state.dispositions[_SIGNALS.index(signum)]:
            state.restore_attempts.append(signum)
            if signum == signal.SIGTERM:
                raise state.restore_fault
        return old

    monkeypatch.setattr(launch.stop, "serving_stop_scope", scope)
    monkeypatch.setattr(entry, "serve_private_serving_entry", configured_entry)
    monkeypatch.setattr(entry.startup_lease, "_lease_startup_source_bindings", lease)
    monkeypatch.setattr(stores.ExistingStorePair, "acquire", acquire)
    monkeypatch.setattr(stores._DerivedStore, "close", close_derived)
    monkeypatch.setattr(entry_fixture.turn, "serve_private_serving_turn", turn)
    monkeypatch.setattr(connection, "serve_online_serving_connection", connected)
    monkeypatch.setattr(connection.phrd, "deliver_staged_http_response", deliver)
    monkeypatch.setattr(launch.process, "_close_listener_once", close)
    monkeypatch.setattr(signal, "signal", signal_change)

    def retry_if_held():
        state.hold_pending = False
        if search_custody.pair is not None:
            search_custody.retry_release()

    fixture.cleanup.callback(retry_if_held)
    state.retry_if_held = retry_if_held
    return state


def _status_requests():
    supplied = search_fixture.serving.SUPPLIED
    return [entry_fixture._health_head(), entry_fixture._ready_head(b"Bearer " + supplied)]


def _assert_cleanup(state, fixture, primary=None):
    inst = state.inst
    assert len(state.launch_entries) == 1 and inst["loads"] == []
    listener, = inst["listeners"]
    assert state.closes == [(listener, primary)] and listener.fileno() == -1
    assert all(stream.fileno() == -1 for stream, _, _ in state.accepted)
    assert tuple(signal.getsignal(number) for number in _SIGNALS) == state.dispositions
    for name in ("answer_store_custody", "span_store_custody"):
        holder = fixture.holders[name]
        assert holder.pair is None and not holder._reservation.locked()


def test_checked_private_launch_delivers_health_readiness_and_search(prepared_launch, monkeypatch):
    fx = prepared_launch
    queue = [*_status_requests(), search_fixture._search_request_body()]
    state = _observe_launch(fx, monkeypatch, queue)
    result = _run(fx.prepared, fx.gateway, fx.rerank, fx.holders)
    assert (result.kind, result.reason) == (launch.process.KIND_STOPPED, None)
    assert result is state.entry_result
    _assert_cleanup(state, fx)
    assert len(state.stop_checks) == len(state.leases) == 1
    observed, = state.leases
    assert observed.snapshot.ready
    assert observed.snapshot.snapshot_id == fx.prepared.inventory.snapshot_id
    process_inputs = state.inst["process_kwargs"]
    assert process_inputs["owners"] is fx.prepared.inventory.owners
    assert process_inputs["revision_bindings"] is observed.revision_bindings
    assert process_inputs["store_roots"] is fx.prepared.resources.prepared.roots
    assert process_inputs["support_plan"] is fx.prepared.inventory
    assert process_inputs["slots"]._active == process_inputs["slots"]._answer_active == 0
    assert fx.prepared.resources.startup_resources.resources.resident.encoder._state == "closed"
    stale_end, operation_end = [pair.end for pair in state.pairs]
    assert stale_end is fx.prepared.inventory.end and operation_end is state.accepted[2][2]
    assert len({request_id for _, request_id, _ in state.accepted}) == 3
    assert len({end for _, _, end in state.accepted}) == 3
    assert all(end is not stale_end for _, _, end in state.accepted)
    (_, leaf), = state.inst["leaf_calls"]
    assert leaf["owners"] is fx.prepared.inventory.owners
    assert leaf["store_roots"] is fx.prepared.resources.prepared.roots
    assert leaf["store_custody"] is fx.holders["search_store_custody"]
    assert leaf["originals"] is leaf["derived"] is None and leaf["end"] is operation_end
    health, ready, search = state.inst["peers"]
    assert search_fixture._read_wire(health)[1] == b"alive"
    assert search_fixture._read_wire(ready)[1] == b"ready"
    body = json.loads(search_fixture._read_wire(search)[1])
    assert (body["status"], body["request_id"], body["snapshot_id"]) == (
        "success", state.accepted[2][1], fx.prepared.inventory.snapshot_id,
    )
    assert [(hit["document_id"], hit["rerank_score"]) for hit in body["hits"]] == [
        ("a", 0.5), ("c", 0.25),
    ]
    assert set(fx.world["transport"].results(OWNER)) == {body["request_id"]}
    assert fx.holders["search_store_custody"].pair is None


def test_checked_private_launch_admits_only_the_effective_mode(prepared_launch, monkeypatch):
    fixture = prepared_launch
    prepared = fixture.prepared
    admitted_declaration = prepared.resources.prepared.declaration
    normal = search_result.MODE_RERANKED
    declared_modes = admitted_declaration.supported_retrieval_modes
    assert declared_modes == {normal, "lexical"}

    def request(route, document):
        body = json.dumps(document).encode()
        return entry_fixture._raw_head("POST", f"/v1/{route}", [
            (b"Host", b"synthetic-014"),
            (b"Authorization", b"Bearer " + search_fixture.serving.SUPPLIED),
            (b"Content-Length", str(len(body)).encode()),
        ]) + body

    search = search_fixture.serving._search_doc()
    omitted = {key: value for key, value in search.items() if key != "retrieval_mode"}
    queue = [
        request("search", omitted),
        request("search", {**search, "retrieval_mode": normal}),
        request("search", {**search, "retrieval_mode": "lexical"}),
        request("answer", answer_fixture._answer_doc(retrieval_mode="lexical")),
    ]
    state = _observe_launch(fixture, monkeypatch, queue)
    policy_checks, slot_checks, refusals = [], [], []
    real_policy = connection.pra._admit_online_operation_fixed_end
    real_slot = entry_fixture.sots.admit_serving_operation
    real_stage = connection.psrv.stage_serving_route_response

    def admit_policy(reader, supplied, *, end, operations):
        policy_checks.append((end, operations))
        return real_policy(reader, supplied, end=end, operations=operations)

    def admit_slot(admission, slots):
        slot_checks.append(admission)
        return real_slot(admission, slots)

    def stage(request_id, value, *, end, body_ceiling_bytes):
        if type(value) is connection.pra.OnlineRouteRefused:
            refusals.append((request_id, value.reason, value.field, end))
        return real_stage(request_id, value, end=end, body_ceiling_bytes=body_ceiling_bytes)

    monkeypatch.setattr(connection.pra, "_admit_online_operation_fixed_end", admit_policy)
    monkeypatch.setattr(entry_fixture.sots, "admit_serving_operation", admit_slot)
    monkeypatch.setattr(connection.psrv, "stage_serving_route_response", stage)
    monkeypatch.setattr(connection.psoa, "_execute_online_serving_answer_store_pair", _unexpected)
    monkeypatch.setattr(entry.psg.GatewayGenerator, "generate_guarded", _unexpected)
    result = _run(prepared, fixture.gateway, fixture.rerank, fixture.holders)

    assert (result.kind, result.reason) == (launch.process.KIND_STOPPED, None)
    _assert_cleanup(state, fixture)
    assert len(state.stop_checks) == len(state.leases) == 1
    assert len({request_id for _, request_id, _ in state.accepted}) == len(state.accepted) == 4
    assert len({end for _, _, end in state.accepted}) == 4
    assert state.inst["process_kwargs"]["supported_retrieval_modes"] == {normal}
    assert admitted_declaration.supported_retrieval_modes is declared_modes
    assert launch._entry_arguments(prepared)["supported_retrieval_modes"] is declared_modes

    expected_ends = [end for _, _, end in state.accepted[:2]]
    assert len(policy_checks) == len(slot_checks) == len(state.inst["binds"]) == 2
    assert len(state.pairs) == 3 and state.pairs[0].end is prepared.inventory.end
    for index, end in enumerate(expected_ends):
        policy_end, operations = policy_checks[index]
        assert operations == ("search", "sources:read")
        assert policy_end is slot_checks[index].end is state.inst["binds"][index] is end
        assert state.pairs[index + 1].end is end
    assert [admission.request.retrieval_mode for admission in slot_checks] == [None, normal]
    assert [kwargs["end"] for _, kwargs in state.inst["leaf_calls"]] == expected_ends
    assert set(fixture.world["transport"].results(OWNER)) == {
        request_id for _, request_id, _ in state.accepted[:2]
    }
    for pair in state.pairs:
        _assert_pair_closed(pair)
    assert prepared.resources.slots._active == prepared.resources.slots._answer_active == 0
    assert fixture.holders["search_store_custody"].pair is None

    peers = state.inst["peers"]
    results = []
    for index, peer in enumerate(peers[:2]):
        head, body = search_fixture._read_wire(peer)
        assert head == entry_fixture._head_bytes(200, entry_fixture.hpr.CONTENT_JSON, len(body))
        document = json.loads(body)
        assert document["request_id"] == state.accepted[index][1]
        assert document["snapshot_id"] == prepared.inventory.snapshot_id
        assert document["status"] == "success" and document["retrieval_mode"] == normal
        assert document["degraded"] is False
        results.append(document["hits"])
    assert results[0] == results[1]
    assert [(hit["document_id"], hit["rerank_score"]) for hit in results[0]] == [
        ("a", 0.5), ("c", 0.25),
    ]
    assert len(refusals) == 2
    for index, peer in enumerate(peers[2:], start=2):
        _, request_id, end = state.accepted[index]
        assert refusals[index - 2][:3] == (request_id, "retrieval_mode", "retrieval_mode")
        assert refusals[index - 2][3] is end
        head, body = search_fixture._read_wire(peer)
        assert head == (
            "HTTP/1.1 422 Unprocessable Entity\r\n"
            f"Content-Type: {entry_fixture.hpr.CONTENT_JSON}\r\n"
            f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n"
        ).encode("ascii")
        assert json.loads(body) == {
            "code": "request-retrieval-mode", "message": "request field invalid",
            "request_id": request_id, "field": "retrieval_mode",
        }


@pytest.mark.parametrize("prepared_launch", (["lexical"],), indirect=True, ids=["lexical-only"])
def test_checked_private_launch_incompatible_modes_refuse_before_owned_work(
    prepared_launch, monkeypatch,
):
    fixture = prepared_launch
    prepared = fixture.prepared
    resources = prepared.resources.startup_resources.resources
    declared_modes = prepared.resources.prepared.declaration.supported_retrieval_modes
    assert declared_modes == {"lexical"}
    assert launch._entry_arguments(prepared)["supported_retrieval_modes"] is declared_modes
    monkeypatch.setattr(launch.stop, "serving_stop_scope", _unexpected)
    monkeypatch.setattr(entry, "serve_private_serving_entry", _unexpected)
    monkeypatch.setattr(entry_fixture.pol, "bootstrap_private_listener", _unexpected)
    assert _run(prepared, fixture.gateway, fixture.rerank, fixture.holders) == _fixed_setup()
    assert resources.resident.encoder is None and not resources.pair._claimed
    assert prepared.resources.prepared.declaration.supported_retrieval_modes is declared_modes


def test_prepared_matching_elapsed_launch_delivers_health_and_unavailable(
    prepared_launch, monkeypatch,
):
    fx = prepared_launch
    requests = [*_status_requests(), search_fixture._search_request_body()]
    state = _observe_launch(fx, monkeypatch, requests, "elapsed")
    original_end = fx.prepared.inventory.end
    monkeypatch.setattr(entry, "time", SimpleNamespace(monotonic=lambda: original_end))
    result = _run(fx.prepared, fx.gateway, fx.rerank, fx.holders)
    assert (result.kind, result.reason) == (launch.process.KIND_STOPPED, None)
    _assert_cleanup(state, fx)
    assert len(state.stop_checks) == 1 and not state.leases and not state.pairs
    resources = fx.prepared.resources.startup_resources.resources
    assert resources.resident.encoder is None and resources.pair.original is None
    assert not resources.resident._claimed and not resources.pair._claimed
    health, ready, search = state.inst["peers"]
    assert search_fixture._read_wire(health)[1] == b"alive"
    assert search_fixture._read_wire(ready)[1] == b"unavailable"
    assert search_fixture._read_wire(search) == search_fixture._refusal_wire(
        503, "profile-unavailable", "serving profile unavailable", state.accepted[2][1],
    )
    assert fx.prepared.resources.slots._active == 0 and not state.inst["binds"]
    assert fx.holders["search_store_custody"].pair is None


def test_stopped_launch_leaves_the_same_pending_search_pair_for_caller(
    prepared_launch, monkeypatch,
):
    fx = prepared_launch
    request = search_fixture._search_request_body()
    state = _observe_launch(fx, monkeypatch, [request, request], "pending")
    result = _run(fx.prepared, fx.gateway, fx.rerank, fx.holders)
    assert (result.kind, result.reason) == (launch.process.KIND_STOPPED, None)
    _assert_cleanup(state, fx)
    startup_pair, pending = state.pairs
    _assert_pair_closed(startup_pair)
    holder = fx.holders["search_store_custody"]
    assert holder.pair is pending and pending.end is state.accepted[0][2]
    assert pending.original._closed and not pending.derived._closed and pending.derived._owner.fds
    assert fx.prepared.resources.slots._active == 0 and not holder._reservation.locked()
    assert len(state.inst["leaf_calls"]) == 2 and len(state.inst["binds"]) == 1
    for peer, (_, request_id, _) in zip(state.inst["peers"], state.accepted, strict=True):
        assert search_fixture._read_wire(peer) == search_fixture._refusal_wire(
            500, "route-internal", "internal route failure", request_id,
        )
    state.retry_if_held()
    assert holder.pair is None
    _assert_pair_closed(pending)


def test_launch_keeps_first_interruption_and_restores_stop_dispositions(
    prepared_launch, monkeypatch,
):
    fx = prepared_launch
    state = _observe_launch(fx, monkeypatch, _status_requests()[:1], "interrupted")
    with pytest.raises(KeyboardInterrupt) as caught:
        _run(fx.prepared, fx.gateway, fx.rerank, fx.holders)
    assert caught.value is state.fault
    _assert_cleanup(state, fx, state.fault)
    assert state.restore_attempts == [signal.SIGTERM, signal.SIGINT]
    assert not state.stop_checks and entry_fixture._read_all(state.inst["peers"][0]) == b""
    assert fx.prepared.resources.startup_resources.resources.resident.encoder._state == "closed"
    assert fx.prepared.resources.slots._active == 0
    trace = state.fault.__traceback__
    while trace is not None and trace.tb_frame.f_code.co_name != "run_private_serving_launch":
        trace = trace.tb_next
    assert trace is not None
    for field in ("prepared", "arguments", "stop_requested", "startup_gateway", "startup_rerank",
                  "search_store_custody", "answer_store_custody", "span_store_custody"):
        assert trace.tb_frame.f_locals[field] is None


@pytest.mark.parametrize("case", ("declaration", "application", "batch", "digest", "elapsed"))
def test_invalid_checked_preparation_keeps_setup_result(
    approved_files, tmp_path, monkeypatch, case,  # noqa: F811
):
    declaration_path, app_path = approved_files
    raw = batch_fixture._wire({"schema": 1, "jobs": [batch_fixture._synthetic_row(0)]})
    if case == "declaration":
        Path(declaration_path).write_bytes(b"{")
    elif case == "application":
        Path(app_path).write_bytes(b"{")
    elif case == "batch":
        raw = b"{"
    batch = batch_fixture._leaf(tmp_path, raw)
    sha256 = "0" * 64 if case == "digest" else batch_fixture._expected(raw)
    end = time.monotonic() + (-1.0 if case == "elapsed" else 10.0)
    monkeypatch.setattr(launch.job_inputs, "prepare_serving_job_inventory", _unexpected)
    monkeypatch.setattr(entry.pse.ServingResidentEncoder, "acquire", _unexpected)
    monkeypatch.setattr(entry_fixture.pol, "bootstrap_private_listener", _unexpected)
    result = launch.prepare_private_serving_launch(
        declaration_path, app_path, batch, sha256, startup_end=end, **_AUTHORITY,
    )
    assert result == _fixed_setup()


def _unopened_launch(paths):
    end = time.monotonic() + 10.0
    resources = launch.operator.prepare_serving_operator_resources(*paths, startup_end=end)
    declared = resources.prepared.declaration
    inventory = launch.ServingOwnerInventory(
        declared.expected_snapshot_id, declared.expected_generation, end, (object(),),
    )
    return launch.PreparedPrivateServingLaunch(resources, inventory, runtime=None, **_AUTHORITY)


@pytest.mark.parametrize(
    "case", ("foreign", "partial", "foreign-resources", "inventory-end", "snapshot", "generation",
             "holder"),
)
def test_conflicting_prepared_launch_refuses_before_owned_work(
    approved_files, monkeypatch, case,  # noqa: F811
):
    prepared = _unopened_launch(approved_files)
    resources, inventory = prepared.resources, prepared.inventory
    end = inventory.end
    gateway = entry.PrivateServingStartupGateway()
    rerank = object.__new__(entry.PrivateServingStartupRerank)
    holders = _holders()
    if case == "foreign":
        prepared = SimpleNamespace(resources=resources, inventory=inventory)
    elif case == "partial":
        prepared = object.__new__(launch.PreparedPrivateServingLaunch)
    elif case == "foreign-resources":
        prepared = replace(prepared, resources=SimpleNamespace(prepared=resources.prepared))
    elif case == "inventory-end":
        other_end = float.fromhex(end.hex())
        assert end == other_end and end is not other_end
        prepared = replace(prepared, inventory=replace(inventory, end=other_end))
    elif case == "snapshot":
        prepared = replace(prepared, inventory=replace(inventory, snapshot_id="sha256:" + "1" * 64))
    elif case == "generation":
        other_inventory = replace(inventory, generation=inventory.generation + 1)
        prepared = replace(prepared, inventory=other_inventory)
    else:
        holders["span_store_custody"] = holders["answer_store_custody"]

    monkeypatch.setattr(launch.stop, "serving_stop_scope", _unexpected)
    monkeypatch.setattr(entry.pse.ServingResidentEncoder, "acquire", _unexpected)
    monkeypatch.setattr(entry_fixture.pol, "bootstrap_private_listener", _unexpected)
    assert _run(prepared, gateway, rerank, holders) == _fixed_setup()
    assert resources.startup_resources.resources.resident.encoder is None
    assert not resources.startup_resources.resources.pair._claimed


def test_launch_keeps_fixed_refusal_through_ordinary_stop_cleanup(
    approved_files, monkeypatch,  # noqa: F811
):
    declaration_path = Path(approved_files[0])
    declared = json.loads(declaration_path.read_bytes())
    declared["supported_retrieval_modes"] = [search_result.MODE_RERANKED]
    declaration_path.write_text(json.dumps(declared), encoding="utf-8")
    prepared = _unopened_launch(approved_files)
    refusal = launch.process.PrivateServingProcessOutcome(
        launch.process.KIND_REFUSED, launch.process.REASON_STARTUP,
    )
    before = tuple(signal.getsignal(number) for number in _SIGNALS)
    actual_signal = signal.signal
    restored = []

    def refuse(**kwargs):
        assert kwargs["config_path"] is prepared.resources and not kwargs["stop_requested"]()
        return refusal

    def signal_change(signum, disposition):
        old = actual_signal(signum, disposition)
        if disposition is before[_SIGNALS.index(signum)]:
            restored.append(signum)
            if signum == signal.SIGTERM:
                raise OSError("bounded ordinary stop cleanup fault")
        return old

    monkeypatch.setattr(entry, "serve_private_serving_entry", refuse)
    monkeypatch.setattr(signal, "signal", signal_change)
    result = _run(
        prepared, entry.PrivateServingStartupGateway(),
        object.__new__(entry.PrivateServingStartupRerank), _holders(),
    )
    assert result is refusal
    assert restored == [signal.SIGTERM, signal.SIGINT]
    assert tuple(signal.getsignal(number) for number in _SIGNALS) == before


@pytest.fixture
def checked_answer_launch(request, server, declaration, tmp_path, monkeypatch):  # noqa: F811
    approved_bundles = {}
    real_publish = checked_fixture.ingestion_store.publish

    def publish(originals, derived, metadata, members):
        bundle = real_publish(originals, derived, metadata, members)
        approved_bundles[json.loads(metadata)["revision_id"]] = bundle
        return bundle

    with monkeypatch.context() as producer:
        producer.setattr(checked_fixture.ingestion_store, "publish", publish)
        retained = request.getfixturevalue("retained_proof_world")
    world = retained["world"]
    selected = retained["held"]
    retained["owner"].close()
    retained["encoder"].close()
    assert set(approved_bundles) == {world["rev_a"].revision_id, world["rev_b"].revision_id}
    references = checked_fixture._approved_job_inputs(
        tmp_path / "approved-jobs", world, approved_bundles,
    )
    raw_batch = batch_fixture._wire(batch_fixture._document(references))
    batch = batch_fixture._leaf(tmp_path, raw_batch)
    digest = batch_fixture._expected(raw_batch)
    policy_root, policy_payload, _ = source_fixture._policy(
        tmp_path, selected.data.membership.entries,
    )
    definition, runtime = retained["composition"].definition, retained["composition"].runtime
    resident_root = tmp_path / "resident"
    resident_root.mkdir(mode=0o700)
    resident = encoder_fixture._serving_world(
        resident_root, monkeypatch, tokenizer_path=definition.artifact, native_runtime=runtime,
    )
    gateway_server = gateway_fixture.loopback_scenario(
        server, answer_text=getattr(request, "param", answer_fixture.ANSWERED_JSON),
    )
    config, manifest, worker, scope, facts = _profile_inputs(
        retained["composition"].worker.tokenizer_fingerprint,
    )
    worker = replace(worker, epoch=1)
    selection = retained["composition"].profile.selection
    startup_end = time.monotonic() + 28.0
    startup = entry_fixture._startup(
        query_profile=selection.query.name, rerank_profile=selection.rerank.name,
        startup_end=startup_end,
    )
    payload = entry_fixture._startup_fixture_payload()
    payload["generator"]["route"]["base_url"] = gateway_server.url
    payload["generator"]["max_retries"] = 0
    payload["profiles"] = [profile.model_dump(mode="json") for profile in config.profiles]
    payload["serving_store_roots"] = {
        "originals": str(world["store_root"]), "derived": str(world["derived_root"]),
        "snapshots": str(retained["root"]),
    }
    payload["serving_process"].update(accept_wait_seconds=2.0, operation_duration_seconds=28.0)
    declaration.update(
        policy_root=str(policy_root), encoder_declaration=str(resident["enc_path"]),
        expected_snapshot_id=selected.pointer.snapshot_id,
        expected_generation=selected.pointer.generation,
        query_profile=startup.query_profile, rerank_profile=startup.rerank_profile,
        code_scope=startup.code_scope, model_scope=startup.model_scope,
        runtime_scope=startup.runtime_scope,
        supported_retrieval_modes=sorted(answer_fixture.MODES),
        supported_response_languages=sorted(answer_fixture.LANGUAGES),
        aggregate_read_cap=sum(rev.source.size for rev in (world["rev_a"], world["rev_b"])),
        total_slots=2, per_principal_slots=1, address_capacity=1,
    )
    files = operator_fixture._write_files(tmp_path / "approved", declaration, payload)
    loads, checks = [], []
    real_declaration = operator_fixture.checked_file.read_serving_declaration
    real_load = entry_fixture.cfg.load_config
    real_batch = launch.batch_file.read_approved_serving_job_batch
    real_inventory = launch.job_inputs.prepare_serving_job_inventory

    def read_declaration(path, end):
        assert path is files[0] and end is startup_end
        checks.append("declaration")
        return real_declaration(path, end)

    def load(path):
        application = real_load(path)
        loads.append((path, application))
        return application

    def read_batch(path, expected, end):
        assert path is batch and expected is digest and end is startup_end
        observed = real_batch(path, expected, end)
        assert observed == references
        checks.append(observed)
        return observed

    def build_inventory(application, checked, **kwargs):
        assert application.startup_end is startup_end and checked is checks[-1]
        assert application.config is loads[-1][1]
        observed = real_inventory(application, checked, **kwargs)
        checks.append(observed)
        return observed

    monkeypatch.setattr(operator_fixture.checked_file, "read_serving_declaration", read_declaration)
    monkeypatch.setattr(entry_fixture.cfg, "load_config", load)
    monkeypatch.setattr(launch.batch_file, "read_approved_serving_job_batch", read_batch)
    monkeypatch.setattr(launch.job_inputs, "prepare_serving_job_inventory", build_inventory)
    prepared = launch.prepare_private_serving_launch(
        *files, batch, digest, startup_end=startup_end, grants=checked_fixture.GRANTS_OK,
        restrictions=None, template_id=checked_fixture.TEMPLATE_ID,
        policy=answer_fixture.v2.POLICY, policy_observation=lambda: answer_fixture.v2.POLICY,
    )
    assert type(prepared) is launch.PreparedPrivateServingLaunch
    bundle, inventory = prepared.resources, prepared.inventory
    assert checks == ["declaration", references, inventory] and checks[-1] is inventory
    assert inventory.end is bundle.prepared.startup_end is startup_end
    assert (inventory.snapshot_id, inventory.generation) == (retained["final"], 2)
    assert tuple(owner.chunk_id for owner in inventory.owners) == tuple(
        world[f"chunk_{name}"].chunk_id for name in ("b3", "a", "b0")
    )
    assert Path(batch).read_bytes() == raw_batch
    checked_paths = [Path(path) for path in (*files, batch)]
    for reference in references:
        path = Path(reference.declaration_path)
        checked_paths.extend((path, path.with_name("plan.json")))
    checked_files = {path: path.read_bytes() for path in checked_paths}

    application = bundle.prepared.config
    observed = entry.pss.SnapshotObservation(inventory.snapshot_id, worker.epoch, True)
    chosen, route = entry.pss.configured_online_selection(
        application, observed, startup.rerank_profile, startup.query_profile,
        code_scope=startup.code_scope, model_scope=startup.model_scope,
        runtime_scope=startup.runtime_scope,
    )
    rendered, rendered_units = [], []

    def count_bytes(body):
        assert type(body) is bytes and not gateway_server.requests
        rendered.append(body)
        units = gateway_fixture.count_units(body)
        rendered_units.append(units)
        return units

    budget = gateway_budget.prepare_serving_gateway_budget(
        application.generator, chosen.runtime_scope,
        gateway_budget.GatewayTextCountDeclaration(
            route.route_identity, chosen.runtime_scope, gateway_fixture.POLICY,
            gateway_fixture.SYNTHETIC_BUILD, answer_fixture.RENDER_CAPACITY, 16_384, count_bytes,
        ),
        end=startup_end,
    )
    gateway = entry.PrivateServingStartupGateway(
        entry_fixture._synthetic_current(chosen, route), budget,
    )
    with ExitStack() as cleanup:
        rerank = attachment.prepare_serving_rerank_attachment(
            str(retained["troot"]), end=startup_end, client_exchange_cap=15.0,
            manifest=manifest, worker=worker, serving_scope=scope, gate_evidence=facts,
            definition=definition, runtime=runtime, limit=retained["composition"].limit,
        )
        cleanup.callback(rerank.client.close)
        holders = _holders()
        yield SimpleNamespace(
            prepared=prepared, bundle=bundle, slots=bundle.slots, selected=selected, world=world,
            retained=retained, gateway=gateway, rerank=rerank, holders=holders, cleanup=cleanup,
            deps={"span_store_custody": holders["span_store_custody"]}, files=files, loads=loads,
            policy_root=policy_root, policy_payload=policy_payload, gateway_server=gateway_server,
            rendered=rendered, rendered_units=rendered_units, checked_files=checked_files,
        )


def _observe_checked_answer_launch(fixture, monkeypatch, *, single_request=None):
    bundle, inventory = fixture.bundle, fixture.prepared.inventory
    roots = bundle.prepared.roots
    startup = bundle.startup_resources.resources
    answer_custody = fixture.holders["answer_store_custody"]
    state = SimpleNamespace(
        registry=None, connections=[], pairs=[], leases=[], answers=[], nominations=[], reads=[],
        deliveries=[], responses=[], listeners=[], listener_closes=[], peers=[], stops=[],
    )
    exchanges = [(checked_fixture._question() if single_request is None else single_request, 200)]
    real_scope = launch.stop.serving_stop_scope
    real_lease = entry.startup_lease._lease_startup_source_bindings
    real_acquire = stores.ExistingStorePair.acquire
    real_answer = connection.psoa._execute_online_serving_answer_store_pair
    real_register = checked_fixture.addresses.register_answer_citations_guarded_at_end
    real_bind = checked_fixture.packs._bind_serving_support
    real_read = checked_fixture.support.verify_original_read
    real_bootstrap = entry_fixture.pol.bootstrap_private_listener
    real_connected = connection.serve_online_serving_connection
    real_deliver = connection.phrd.deliver_staged_http_response
    real_turn = entry_fixture.turn.serve_private_serving_turn
    real_close = launch.process._close_listener_once

    @contextmanager
    def stop_scope():
        with real_scope() as requested:
            assert not requested()
            state.requested = requested
            yield requested

    def lease(*args, **kwargs):
        pair, originals, derived, reader, snapshot, generation, root, encoder = args
        assert pair is startup.pair and pair.end is startup.resident.end is inventory.end
        assert originals is roots.originals and derived is roots.derived and root is roots.snapshots
        assert reader is bundle.reader and encoder is startup.resident.encoder
        assert kwargs["owners"] is inventory.owners
        assert (snapshot, generation) == (inventory.snapshot_id, inventory.generation)
        result = real_lease(*args, **kwargs)
        assert result.snapshot == entry.pss.SnapshotObservation(snapshot, 1, True)
        _assert_pair_closed(pair)
        state.leases.append(result)
        return result

    def acquire(pair, originals, derived):
        assert originals is roots.originals and derived is roots.derived
        index = len(state.pairs)
        expected = (startup.pair, answer_custody.pair, fixture.deps["span_store_custody"].pair)
        assert pair is expected[index]
        assert pair.end is (inventory.end if index == 0 else state.connections[-1][2])
        assert bundle.slots._active == (1 if index == 1 else 0)
        state.pairs.append(pair)
        return real_acquire(pair, originals, derived)

    def execute(handoff, **kwargs):
        assert handoff.end is handoff.route_admission.operation.admission._end
        assert handoff.end is state.connections[-1][2]
        assert kwargs["pool"] is bundle.slots and kwargs["store_custody"] is answer_custody
        assert kwargs["store_pair"] is None and kwargs["annotation_owner"] is None
        assert kwargs["owners"] is inventory.owners and kwargs["support_plan"] is inventory
        assert kwargs["original_root"] is roots.originals
        assert kwargs["derived_root"] is roots.derived
        assert kwargs["store_root"] is roots.snapshots
        fixture.registry = state.registry = kwargs["address_owner"]
        state.answers.append(handoff)
        return real_answer(handoff, **kwargs)

    def bind(owners, pointer, source, hit, scope_sha256, end):
        assert end is state.answers[-1].end and source.catalog_id == fixture.retained["catalog_id"]
        assert (pointer.snapshot_id, pointer.generation) == (
            inventory.snapshot_id, inventory.generation,
        )
        assert hit.chunk_id == fixture.world["chunk_a"].chunk_id
        result = real_bind(owners, pointer, source, hit, scope_sha256, end)
        nomination, = result.values()
        assert nomination.annotation_owner is owners[hit.chunk_id] is inventory.owners[1]
        assert nomination.ordinal == hit.ordinal and nomination.contributor_ordinals == ()
        state.nominations.append(nomination)
        return result

    def read(originals, revision, *, end):
        assert end is state.answers[-1].end and revision == fixture.world["rev_a"]
        assert originals is state.pairs[-1].original
        result = real_read(originals, revision, end=end)
        assert result == fixture.world["raw_a"]
        state.reads.append((revision.revision_id, end))
        return result

    def register(owner, answer, pack, request_id, admission, operation, record, ids, end):
        assert end is state.answers[-1].end and answer_custody.pair is None
        assert not answer_custody._reservation.locked()
        _assert_pair_closed(state.pairs[-1])
        return real_register(
            owner, answer, pack, request_id, admission, operation, record, ids, end,
        )

    def send(listener, request):
        peer = fixture.cleanup.enter_context(socket.create_connection(listener.getsockname(), 2))
        peer.sendall(request)
        state.peers.append(peer)

    def bootstrap(*args):
        assert state.pairs == [startup.pair] and len(state.leases) == 1
        listener = real_bootstrap(*args)

        @fixture.cleanup.callback
        def close_if_open():
            if listener.fileno() >= 0:
                listener.close()

        state.listeners.append(listener)
        send(listener, exchanges[0][0])
        return listener

    def connected(stream, **kwargs):
        assert kwargs["owners"] is inventory.owners and kwargs["store_roots"] is roots
        assert kwargs["originals"] is kwargs["derived"] is None
        assert kwargs["snapshot"] is state.leases[0].snapshot
        assert kwargs["selection"].policy_epoch == kwargs["profile"].epoch == 1
        state.connections.append((stream, kwargs["request_id"], kwargs["end"]))
        return real_connected(stream, **kwargs)

    def deliver(staged, stream, *, end, send_chunk_bytes):
        accepted, _, accepted_end = state.connections[-1]
        assert stream is accepted and end is accepted_end and bundle.slots._active == 0
        assert all(holder.pair is None for holder in fixture.holders.values())
        if staged.status == 200:
            assert state.pairs[-1].end is end
            _assert_pair_closed(state.pairs[-1])
        state.deliveries.append(end)
        return real_deliver(staged, stream, end=end, send_chunk_bytes=send_chunk_bytes)

    def turn(listener, **kwargs):
        assert not state.requested()
        outcome = real_turn(listener, **kwargs)
        assert outcome.connection.kind == connection.KIND_COMPLETE
        index = len(state.responses)
        response = source_fixture._response(state.peers[-1], exchanges[index][1])
        state.responses.append(response)
        if single_request is None and index == 0:
            assert response["status"] == "answered", response
            citation, = response["citations"]
            answer_fixture._publish_selection(fixture.policy_root, 2, fixture.policy_payload)
            path = citation["source_path"]
            unknown = path[:-1] + ("1" if path.endswith("0") else "0")
            journey = source_fixture.journey
            exchanges.extend([
                (journey._get(path, journey.SOURCE_SUPPLIED), 200),
                (journey._get(path, journey.DENIED_SUPPLIED), 404),
                (journey._get(unknown, journey.SOURCE_SUPPLIED), 404),
            ])
        if index + 1 < len(exchanges):
            send(listener, exchanges[index + 1][0])
        else:
            signal.raise_signal(signal.SIGTERM)
            assert state.requested()
            state.stops.append(outcome)
        return outcome

    def close(listener, primary):
        state.listener_closes.append((listener, primary))
        return real_close(listener, primary)

    monkeypatch.setattr(launch.stop, "serving_stop_scope", stop_scope)
    monkeypatch.setattr(entry.startup_lease, "_lease_startup_source_bindings", lease)
    monkeypatch.setattr(stores.ExistingStorePair, "acquire", acquire)
    monkeypatch.setattr(connection.psoa, "_execute_online_serving_answer_store_pair", execute)
    monkeypatch.setattr(
        checked_fixture.addresses, "register_answer_citations_guarded_at_end", register,
    )
    monkeypatch.setattr(checked_fixture.packs, "_bind_serving_support", bind)
    monkeypatch.setattr(checked_fixture.support, "verify_original_read", read)
    monkeypatch.setattr(entry_fixture.pol, "bootstrap_private_listener", bootstrap)
    monkeypatch.setattr(connection, "serve_online_serving_connection", connected)
    monkeypatch.setattr(connection.phrd, "deliver_staged_http_response", deliver)
    monkeypatch.setattr(entry_fixture.turn, "serve_private_serving_turn", turn)
    monkeypatch.setattr(launch.process, "_close_listener_once", close)
    return state


def test_checked_private_launch_delivers_answer_and_owned_literal_span(
    checked_answer_launch, monkeypatch,
):
    fixture = checked_answer_launch
    inventory = fixture.prepared.inventory
    prototypes = checked_fixture._annotation_inventory({"owners": inventory.owners})
    journal_before = checked_fixture._durable_annotation_files(prototypes)
    assert len(journal_before) == 3
    transport = fixture.retained["transport"]
    prior_results = set(transport.results(OWNER))
    checked_fixture._prefer_fixture_document(
        fixture.retained["collaborator"], transport, "Data Titre",
    )
    checked = checked_fixture._guarded_observations(monkeypatch, fixture)
    state = _observe_checked_answer_launch(fixture, monkeypatch)
    span = span_fixture._observe_span(fixture, state, monkeypatch, "delivered")
    fixture.holders["span_store_custody"] = span.custody
    dispositions = tuple(signal.getsignal(number) for number in _SIGNALS)
    measurements = []

    def count_evidence(sequence):
        assert not fixture.rendered and not fixture.gateway_server.requests
        count = answer_fixture._character_count(sequence)
        measurements.append((sequence, count))
        return count

    result = launch.run_private_serving_launch(
        fixture.prepared, startup_gateway=fixture.gateway, startup_rerank=fixture.rerank,
        count=1, budget=10_000, count_sequence=count_evidence,
        output_reserve=16, deadline_seconds=20.0, **fixture.holders,
    )
    assert (result.kind, result.reason) == (launch.process.KIND_STOPPED, None)
    (loaded_path, loaded_app), = fixture.loads
    assert loaded_path == fixture.files[1] and loaded_app is fixture.bundle.prepared.config
    assert all(path.read_bytes() == data for path, data in fixture.checked_files.items())
    assert checked_fixture._durable_annotation_files(prototypes) == journal_before
    listener, = state.listeners
    assert state.listener_closes == [(listener, None)] and listener.fileno() == -1
    assert len(state.stops) == 1
    assert tuple(signal.getsignal(number) for number in _SIGNALS) == dispositions
    startup_pair, answer_pair, span_pair = state.pairs
    assert len(set(state.pairs)) == 3
    _, request_ids, ends = zip(*state.connections, strict=True)
    answer_id, span_id, denied_id, unknown_id = request_ids
    answer_end, span_end, denied_end, unknown_end = ends
    assert len(set(request_ids)) == 4 and answer_end < span_end < denied_end < unknown_end
    assert all(end is not startup_pair.end for end in ends)
    for delivery_end, end in zip(state.deliveries, ends, strict=True):
        assert delivery_end is end
    assert answer_pair.end is answer_end and span_pair.end is span_end
    assert all(stream.fileno() == -1 for stream, _, _ in state.connections)
    for pair in state.pairs:
        _assert_pair_closed(pair)
    for holder in fixture.holders.values():
        assert holder.pair is None and not holder._reservation.locked()
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert fixture.bundle.startup_resources.resources.resident.encoder._state == "closed"

    (admission, pin, query), = checked.queries
    hit = query.stage.hits[0].hit
    assert admission.end is answer_end and pin.state == "CLOSED"
    assert hit.chunk_id == fixture.world["chunk_a"].chunk_id
    nomination, = state.nominations
    reference = fixture.selected.data.membership.references[nomination.ordinal]
    (journal, plan, job, chunk, member), = checked.complete
    assert journal is nomination.annotation_owner.journal_root
    assert plan is nomination.annotation_owner.plan_bytes
    assert (job, sha256(plan).hexdigest(), member) == (
        reference.job_id, reference.plan_sha256, reference.member_sha256,
    )
    assert chunk == hit.chunk_id and state.reads == [(hit.revision_id, answer_end)]
    assert state.reads[0][1] is answer_end
    scope, = checked.scopes
    (prototype, builder), = checked.builders
    assert prototype is nomination.annotation_owner.builder and builder._grants is scope.grants
    assert scope.end is answer_end
    assert checked.events == ["verified", "pin-closed", "registered", "slot-released"]
    block = fixture.world["data_block"]
    assert measurements == [(((block.text,),), len(block.text))]
    provider_request, = fixture.gateway_server.requests
    assert provider_request.path == answer_fixture.RESPONSES_PATH
    assert fixture.rendered == [provider_request.body]
    assert json.loads(provider_request.body)["max_output_tokens"] == 16
    rendered = checked_fixture._rendered_evidence(fixture.gateway_server)
    assert rendered == f'Evidence:\n[E1] version "1" {block.text}'
    assert fixture.world["ctx_a"] != block.text
    assert set(transport.results(OWNER)) - prior_results == {answer_id}

    answer, excerpt, denied, unknown = state.responses
    (pack, registration, registered_id), = checked.registrations
    evidence, = pack.excerpts
    address, = registration.bindings
    citation, = answer["citations"]
    expected_span, = citation["source_spans"]
    assert answer["request_id"] == registered_id == answer_id and excerpt["request_id"] == span_id
    assert answer["snapshot_id"] == excerpt["snapshot_id"] == inventory.snapshot_id
    assert citation["source_path"] == checked_fixture.citation_registry.source_path(
        address.selector,
    )
    assert checked_fixture.addresses.read_source_address(
        state.registry, address.revision_id, address.span_id,
    ) is address
    assert excerpt["revision_id"] == citation["document_revision"] == hit.revision_id
    assert excerpt["document_id"] == citation["document_id"] == "a"
    assert excerpt["excerpt"] == block.text and evidence.excerpt_bytes == block.text.encode()
    assert evidence.excerpt_bytes in fixture.world["raw_a"] and evidence.anchor == block.anchor
    assert (expected_span["block_id"], expected_span["start"], expected_span["end"]) == (
        block.block_id, 0, len(block.text),
    )
    assert excerpt["source_span"] == {**expected_span, "anchor": block.anchor}
    operation, denied_operation, unknown_operation = span.operations
    assert operation.pair is span_pair and operation.end is span_end and operation.confirmed is True
    assert operation.events == [
        "authorized", "reserve", "attach", "pin-closed", "terminal",
        "derived-close", "original-close", "settled", "final-cutoff",
    ]
    for refusal, refused_operation, request_id, end in (
        (denied, denied_operation, denied_id, denied_end),
        (unknown, unknown_operation, unknown_id, unknown_end),
    ):
        assert refusal == {
            "request_id": request_id,
            "code": "source-unavailable",
            "message": "resource unavailable",
        }
        assert refused_operation.request_id == request_id and refused_operation.end is end
        assert refused_operation.authorization is refused_operation.pair is None
        assert not refused_operation.events
    assert (denied_operation.captures, unknown_operation.captures) == (1, 0)


@pytest.mark.parametrize(
    ("checked_answer_launch", "budget", "expected_status", "limitation"),
    (
        (followup_fixture.CLARIFICATION_JSON, 10_000,
         "clarification_required", "unresolved_referent"),
        (followup_fixture.CLARIFICATION_JSON, 1, "insufficient_evidence", "insufficient-evidence"),
    ),
    indirect=["checked_answer_launch"],
    ids=["clarification", "pre-generation-insufficient"],
)
def test_checked_private_launch_delivers_bounded_followup_outcome(
    checked_answer_launch, monkeypatch, budget, expected_status, limitation,
):
    fixture = checked_answer_launch
    transport = fixture.retained["transport"]
    prior_results = set(transport.results(OWNER))
    checked_fixture._prefer_fixture_document(
        fixture.retained["collaborator"], transport, "Data Titre",
    )
    identifier = "REF-014/β_7"
    question = f"{answer_fixture.DOC} {identifier}"
    history = (("user", f"Poglej {identifier}."), ("assistant", "Katero nastavitev?"))
    body = json.dumps(answer_fixture._answer_doc(
        question=question, history=history, product_version="1",
    )).encode()
    request = entry_fixture._raw_head("POST", "/v1/answer", [
        (b"Host", b"synthetic-014"),
        (b"Authorization", b"Bearer " + answer_fixture.SUPPLIED),
        (b"Content-Length", str(len(body)).encode()),
    ]) + body

    checked = checked_fixture._guarded_observations(monkeypatch, fixture)
    state = _observe_checked_answer_launch(fixture, monkeypatch, single_request=request)
    dispositions = tuple(signal.getsignal(number) for number in _SIGNALS)
    queries, terminal_rechecks, released, measurements = [], [], [], []
    real_search = checked_fixture.query._search_retained_rerank_data_fixed_end
    answer_route = connection.psoa.par
    real_terminal = answer_route._terminal_release

    def search(originals, derived, root, owner, encoder, text, provider, *, end, **kwargs):
        handoff, = state.answers
        admission = handoff.route_admission
        assert text is admission.request.question and text == question
        assert admission.request.history == history
        assert end is handoff.end is admission.end is state.connections[-1][2]
        queries.append((text, end))
        return real_search(originals, derived, root, owner, encoder, text, provider,
                           end=end, **kwargs)

    def terminal(admission, staged, byte_ceiling, request_id, end, *bindings):
        handoff, = state.answers
        record = admission.operation.admission
        assert admission is handoff.route_admission and end is handoff.end is record._end
        assert request_id == state.connections[-1][1] and bindings[-1] == expected_status
        assert fixture.slots._answer_active == 1
        assert fixture.holders["answer_store_custody"].pair is None
        _assert_pair_closed(state.pairs[-1])
        assert state.registry.remaining == state.registry.capacity == 1
        real_recheck = type(record).recheck

        def recheck(current, *, deadline_ms):
            assert current is record and current._end is end
            assert 0 < deadline_ms <= 28_000
            valid = real_recheck(current, deadline_ms=deadline_ms)
            terminal_rechecks.append((end, valid))
            return valid

        with monkeypatch.context() as terminal_observation:
            terminal_observation.setattr(type(record), "recheck", recheck)
            result = real_terminal(admission, staged, byte_ceiling, request_id, end, *bindings)
        assert result.payload == staged.payload and result.request_id == request_id
        released.append(result.payload)
        return result

    def count_evidence(sequence):
        assert not fixture.rendered and not fixture.gateway_server.requests
        count = answer_fixture._character_count(sequence)
        measurements.append((sequence, count))
        return count

    monkeypatch.setattr(checked_fixture.query, "_search_retained_rerank_data_fixed_end", search)
    monkeypatch.setattr(answer_route, "_terminal_release", terminal)
    result = launch.run_private_serving_launch(
        fixture.prepared, startup_gateway=fixture.gateway, startup_rerank=fixture.rerank,
        count=1, budget=budget, count_sequence=count_evidence,
        output_reserve=16, deadline_seconds=20.0, **fixture.holders,
    )
    assert (result.kind, result.reason) == (launch.process.KIND_STOPPED, None)
    (stream, request_id, accepted_end), = state.connections
    assert stream.fileno() == -1
    assert queries == [(question, accepted_end)] and queries[0][1] is accepted_end
    assert terminal_rechecks == [(accepted_end, True)] and terminal_rechecks[0][0] is accepted_end
    (admission, pin, query), = checked.queries
    assert admission.end is accepted_end and pin.state == "CLOSED"
    assert query.stage.hits[0].hit.chunk_id == fixture.world["chunk_a"].chunk_id
    assert set(transport.results(OWNER)) - prior_results == {request_id}
    assert checked.events == ["verified", "pin-closed", "slot-released"]
    assert state.reads == [(fixture.world["rev_a"].revision_id, accepted_end)]
    assert not checked.registrations and not state.registry._entries
    assert state.registry.remaining == state.registry.capacity == 1

    release, = released
    response, = state.responses
    assert response == json.loads(release) == {
        "request_id": request_id, "snapshot_id": fixture.prepared.inventory.snapshot_id,
        "status": expected_status, "answer": None, "citations": [], "retrieval_mode": None,
        "degraded": None, "limitations": [limitation],
        "usage": {"source": None, "input_tokens": None, "output_tokens": None},
        "timings_ms": {"retrieval": None, "reranking": None, "generation": None},
    }
    block = fixture.world["data_block"]
    assert measurements == [(((block.text,),), len(block.text))]
    if expected_status == "clarification_required":
        posted, = fixture.gateway_server.requests
        assert posted.path == answer_fixture.RESPONSES_PATH and fixture.rendered == [posted.body]
        assert fixture.rendered_units == [(len(posted.body) + 3) // 4]
        gateway_document = json.loads(posted.body)
        assert gateway_document["instructions"] == (
            followup_fixture.pegen.EVIDENCE_INSTRUCTIONS_FOLLOWUP
        )
        message, = gateway_document["input"]
        assert message["role"] == "user"
        assert message["content"] == [{"type": "input_text", "text": text} for text in (
            question,
            f"[history:user] Poglej {identifier}.",
            "[history:assistant] Katero nastavitev?",
            '[response_language] "sl"', f'Evidence:\n[E1] version "1" {block.text}',
        )]
        assert gateway_document["max_output_tokens"] == 16 and gateway_document["store"] is False
    else:
        assert len(block.text) > budget
        assert not fixture.rendered and not fixture.rendered_units
        assert not fixture.gateway_server.requests

    startup_pair, answer_pair = state.pairs
    assert startup_pair.end is fixture.prepared.inventory.end
    assert startup_pair.end is not accepted_end
    assert answer_pair.end is state.deliveries[0] is accepted_end
    assert len(state.deliveries) == len(state.stops) == len(state.leases) == 1
    listener, = state.listeners
    assert state.listener_closes == [(listener, None)] and listener.fileno() == -1
    assert tuple(signal.getsignal(number) for number in _SIGNALS) == dispositions
    for pair in state.pairs:
        _assert_pair_closed(pair)
    for holder in fixture.holders.values():
        assert holder.pair is None and not holder._reservation.locked()
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert fixture.bundle.startup_resources.resources.resident.encoder._state == "closed"
    (loaded_path, loaded_app), = fixture.loads
    assert loaded_path == fixture.files[1] and loaded_app is fixture.bundle.prepared.config
    assert all(path.read_bytes() == data for path, data in fixture.checked_files.items())
