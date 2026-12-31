"""One real configured answer owner and its delivered historical citation."""

from contextlib import ExitStack
import json
import os
from pathlib import Path
import socket
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import (
    private_online_answer_route as answer_route,
    private_online_serving_answer as serving_answer,
    private_online_serving_operator_resources as supply,
    private_online_source_route as historical,
    private_online_source_address as addresses,
)
from slaif_raggedized_helper import private_online_answer_wire as answer_wire

import test_private_online_answer_route as answer_fixture
import test_private_online_serving_answer as accepted_fixture
import test_private_online_serving_configured_source_views as source_fixture
import test_private_online_serving_encoder as encoder_fixture
import test_private_online_serving_entry as entry_fixture
import test_private_online_serving_operator_resources as operator_fixture
from test_evidence_original_support import support_world  # noqa: F401
from test_private_evidence_retained_fixture import retained_proof_world  # noqa: F401
from test_private_online_serving_operator_input import declaration  # noqa: F401
from test_rerank_normal_composition import OWNER, _profile_inputs

entry = entry_fixture.entry
stores = entry.stores
connection = entry_fixture.conn


@pytest.fixture
def configured(retained_proof_world, server, declaration, tmp_path, monkeypatch):  # noqa: F811
    fixture = retained_proof_world
    selected, entries, revisions = source_fixture._select_three_members(fixture, tmp_path)
    policy_root, policy_payload, reader = source_fixture._policy(tmp_path, entries)
    resident_root = tmp_path / "resident"
    resident_root.mkdir(mode=0o700)
    definition = fixture["composition"].definition
    runtime = fixture["composition"].runtime
    resident = encoder_fixture._serving_world(
        resident_root, monkeypatch, tokenizer_path=definition.artifact, native_runtime=runtime,
    )
    gateway, generator, route = source_fixture._gateway(server)
    transport, client, composition = answer_fixture._fresh_rerank(
        tmp_path, "configured-answer", definition, runtime,
    )
    with ExitStack() as cleanup:
        cleanup.callback(transport.close)
        cleanup.callback(client.close)
        app_path, deps = source_fixture._configured_dependencies(
            fixture, selected, reader, generator, route, tmp_path,
        )
        startup = deps["startup_selection"]
        declaration.update(
            policy_root=str(policy_root), encoder_declaration=str(resident["enc_path"]),
            expected_snapshot_id=selected.pointer.snapshot_id,
            expected_generation=selected.pointer.generation,
            query_profile=startup.query_profile, rerank_profile=startup.rerank_profile,
            code_scope=startup.code_scope, model_scope=startup.model_scope,
            runtime_scope=startup.runtime_scope,
            aggregate_read_cap=sum(revision.source.size for revision in revisions.values()),
            address_capacity=1, total_slots=2, per_principal_slots=1,
        )
        files = operator_fixture._write_files(
            tmp_path / "approved", declaration, json.loads(Path(app_path).read_bytes()),
        )
        config, manifest, worker, scope, facts = _profile_inputs(
            composition.worker.tokenizer_fingerprint,
        )
        loads = []
        entry_fixture._load_spy(monkeypatch, loads)
        bundle = supply.prepare_serving_operator_resources(*files, startup_end=startup.startup_end)
        prepared_rerank = entry.rsq._prepare_retained_rerank_runtime(
            client, config, manifest, worker, end=bundle.prepared.startup_end,
            expected_epoch=worker.epoch, gate_evidence=facts, serving_scope=scope,
            definition=definition, runtime=runtime, limit=composition.limit,
        )
        custody = stores.AnswerStoreCustody()
        deps.update(
            reader=bundle.reader, slots=bundle.slots, startup_selection=bundle.startup_selection,
            startup_resources=bundle.startup_resources, composition=prepared_rerank,
            store_root=bundle.prepared.store_root,
            answer_store_custody=custody,
        )
        yield SimpleNamespace(
            cleanup=cleanup, fixture=fixture, bundle=bundle, selected=selected, deps=deps,
            custody=custody, gateway=gateway, loads=loads, config_path=files[1],
            transport=transport, policy_root=policy_root, policy_payload=policy_payload,
        )


def _assert_pair_closed(pair):
    assert pair.original._closed and pair.derived._closed
    assert pair.original._owner.fds == pair.derived._owner.fds == set()


def _pending_pair(configured):
    custody = configured.custody
    roots = configured.bundle.prepared.roots
    pair = stores.ExistingStorePair(time.monotonic() + 10.0)
    custody.reserve()
    custody.attach(pair)
    try:
        pair.acquire(roots.originals, roots.derived)
        with pair.derived._read_guard, pytest.raises(stores.StorePairError):
            pair.release()
    finally:
        assert custody.settle() is False
    assert pair.original._closed and not pair.derived._closed
    assert pair.derived._owner.fds and custody.pair is pair
    def retry_if_held():
        if custody.pair is pair:
            custody.retry_release()

    configured.cleanup.callback(retry_if_held)
    return pair


def _occupy_answer_slot(configured):
    end = time.monotonic() + 30.0
    owner, peer, handoff, _ = accepted_fixture._owned_answer_input(
        configured.bundle.reader, end,
    )
    with owner, peer:
        slot = entry_fixture.sots.admit_serving_operation(
            handoff.route_admission, configured.bundle.slots,
        )
    assert type(slot) is entry_fixture.sots.ServingOperationSlot
    configured.cleanup.callback(slot.release)


def _observe_answer(configured, monkeypatch, case):
    custody = configured.custody
    slots = configured.bundle.slots
    world = configured.fixture["world"]
    state = SimpleNamespace(owned=[], reserves=[], pairs=[], acquired=[], phases=[], registry=None)
    real_answer = serving_answer._execute_online_serving_answer_store_pair
    real_reserve = custody.reserve
    real_attach = custody.attach
    real_acquire = stores.ExistingStorePair.acquire
    real_settle = custody.settle
    real_stage = answer_wire.stage_answer_response_wire
    real_register = addresses.register_answer_citations_guarded_at_end
    resources = configured.bundle.startup_resources.resources
    roots = configured.bundle.prepared.roots

    def execute(handoff, **kwargs):
        assert kwargs["pool"] is slots
        assert kwargs["store_custody"] is custody and kwargs["store_pair"] is None
        assert kwargs["original_root"] is roots.originals
        assert kwargs["derived_root"] is roots.derived
        assert kwargs["store_root"] is roots.snapshots
        admission = handoff.route_admission
        assert handoff.end is admission.end is admission.operation.admission._end
        state.owned.append(handoff)
        state.registry = kwargs["address_owner"]
        with monkeypatch.context() as support:
            answer_fixture._bind_support_authority(support, world["owners"], admission)
            kwargs["grants"] = admission.operation.admission.grants
            return real_answer(handoff, **kwargs)

    def reserve():
        assert slots._answer_active == 1
        state.reserves.append(custody.pair)
        return real_reserve()

    def attach(pair):
        assert slots._answer_active == 1 and pair.end is state.owned[-1].end
        assert pair.original is pair.derived is None and not pair._claimed
        state.pairs.append(pair)
        state.phases.append("attach")
        return real_attach(pair)

    def acquire(pair, original_root, derived_root):
        assert original_root is roots.originals and derived_root is roots.derived
        if pair is resources.pair:
            assert pair.end is configured.bundle.prepared.startup_end
        elif pair is custody.pair:
            assert pair is state.pairs[0]
            assert pair.end is state.owned[0].end and slots._answer_active == 1
        else:
            span_custody = configured.deps["span_store_custody"]
            assert pair is span_custody.pair and slots._active == 0
        state.acquired.append(pair)
        return real_acquire(pair, original_root, derived_root)

    def settle():
        pair, = state.pairs
        assert slots._answer_active == 1
        _assert_pair_closed(pair)
        assert real_settle()
        assert custody.pair is None and not custody._reservation.locked()
        state.phases.append("settled")
        return True

    def stage(*args, **kwargs):
        assert case == "delivered"
        assert state.phases == ["attach", "settled"] and slots._answer_active == 1
        state.phases.append("strict-stage")
        return real_stage(*args, **kwargs)

    def register(owner, answer, pack, request_id, admission, operation, record, ids, end):
        assert case == "delivered" and state.phases[-1] == "strict-stage"
        assert owner is state.registry and owner.remaining == 1
        assert end is state.owned[0].end and admission is state.owned[0].route_admission
        assert request_id == admission.request_id and slots._answer_active == 1
        state.phases.append("registered")
        return real_register(
            owner, answer, pack, request_id, admission, operation, record, ids, end,
        )

    def clock():
        if case == "clean-cutoff" and state.phases[-1:] == ["settled"]:
            return state.owned[0].end
        return time.monotonic()

    def borrowed(*args, **kwargs):
        pytest.fail("the configured answer reached the borrowed answer entry")

    monkeypatch.setattr(serving_answer, "_execute_online_serving_answer_store_pair", execute)
    monkeypatch.setattr(serving_answer, "execute_online_serving_answer", borrowed)
    monkeypatch.setattr(custody, "reserve", reserve)
    monkeypatch.setattr(custody, "attach", attach)
    monkeypatch.setattr(stores.ExistingStorePair, "acquire", acquire)
    monkeypatch.setattr(custody, "settle", settle)
    monkeypatch.setattr(answer_wire, "stage_answer_response_wire", stage)
    monkeypatch.setattr(addresses, "register_answer_citations_guarded_at_end", register)
    monkeypatch.setattr(answer_route, "time", SimpleNamespace(monotonic=clock))
    return state


def _serve(configured, state, monkeypatch, case, span_plan=(("allowed", 200),)):
    resources = configured.bundle.startup_resources.resources
    fixture = configured.fixture
    selected = configured.selected
    world = fixture["world"]
    sockets, peers, connections, responses, span_calls = [], [], [], [], []
    stop = entry_fixture._StopState()
    real_bootstrap = entry_fixture.pol.bootstrap_private_listener
    real_turn = entry_fixture.turn.serve_private_serving_turn
    real_connection = connection.serve_online_serving_connection
    real_span = connection.pssp.read_online_serving_source_span
    real_delivery = connection.phrd.deliver_staged_http_response
    deliveries, queued_spans = [], []

    def send(listener, request):
        peer = configured.cleanup.enter_context(socket.create_connection(listener.getsockname(), 2))
        peers.append(peer)
        peer.sendall(request)

    def bootstrap(*args):
        assert state.acquired == [resources.pair]
        _assert_pair_closed(resources.pair)
        listener = real_bootstrap(*args)
        configured.cleanup.callback(listener.close)
        sockets.append(listener)
        send(listener, source_fixture._answer_request())
        return listener

    def connected(stream, **kwargs):
        assert kwargs["answer_store_custody"] is configured.custody
        assert kwargs["span_store_custody"] is configured.deps.get("span_store_custody")
        assert kwargs["store_roots"] is configured.bundle.prepared.roots
        assert kwargs["originals"] is world["store"] and kwargs["derived"] is world["derived"]
        connections.append((stream, kwargs["request_id"], kwargs["end"]))
        return real_connection(stream, **kwargs)

    def span(handoff, registry, originals, derived, *args, **kwargs):
        assert registry is state.registry
        assert originals is world["store"] and derived is world["derived"]
        assert configured.bundle.slots._active == 0
        assert kwargs["end"] is connections[-1][2]
        span_calls.append(kwargs["end"])
        return real_span(handoff, registry, originals, derived, *args, **kwargs)

    def deliver(staged, stream, *, end, send_chunk_bytes):
        accepted, _, accepted_end = connections[-1]
        assert stream is accepted and end is accepted_end
        if case == "delivered" and not deliveries:
            assert state.phases[-1] == "registered"
            assert configured.custody.pair is None and configured.bundle.slots._active == 0
        if deliveries and getattr(state, "span_proof", None) is not None:
            current_span = state.span_proof.operations[-1]
            assert current_span.end is end
            if staged.status == 200:
                assert current_span.confirmed is True
                assert state.span_proof.custody.pair is None
                _assert_pair_closed(current_span.pair)
        deliveries.append(end)
        return real_delivery(staged, stream, end=end, send_chunk_bytes=send_chunk_bytes)

    def turn(listener, **kwargs):
        outcome = real_turn(listener, **kwargs)
        assert outcome.connection.kind == connection.KIND_COMPLETE
        assert connections[-1][0].fileno() == -1
        if case == "delivered":
            expected_status = 200 if not responses else span_plan[len(responses) - 1][1]
            response = source_fixture._response(peers[-1], expected_status)
            responses.append(response)
            if len(responses) == 1:
                assert response["status"] == "answered", response
                assert state.phases == ["attach", "settled", "strict-stage", "registered"]
                assert configured.bundle.slots._active == 0
                citation, = response["citations"]
                moved = source_fixture.select(
                    world, fixture["root"], fixture["final"], selected.pointer.pointer_bytes,
                    owners=world["owners"],
                )
                assert moved.pointer.generation == selected.pointer.generation + 1
                answer_fixture._publish_selection(
                    configured.policy_root, 2, configured.policy_payload,
                )
                path = citation["source_path"]
                miss = path[:-1] + ("1" if path.endswith("0") else "0")
                for kind, _ in span_plan:
                    supplied = (source_fixture.journey.DENIED_SUPPLIED if kind == "denied"
                                else source_fixture.journey.SOURCE_SUPPLIED)
                    queued_spans.append(source_fixture.journey._get(
                        miss if kind == "miss" else path, supplied,
                    ))
            if queued_spans:
                send(listener, queued_spans.pop(0))
                return outcome
        stop.requested = True
        return outcome

    monkeypatch.setattr(entry_fixture.pol, "bootstrap_private_listener", bootstrap)
    monkeypatch.setattr(entry_fixture.turn, "serve_private_serving_turn", turn)
    monkeypatch.setattr(connection, "serve_online_serving_connection", connected)
    monkeypatch.setattr(connection.pssp, "read_online_serving_source_span", span)
    monkeypatch.setattr(connection.phrd, "deliver_staged_http_response", deliver)
    state.sockets = sockets
    state.peers = peers
    state.connections = connections
    state.responses = responses
    state.span_calls = span_calls
    state.deliveries = deliveries
    return entry_fixture._entry(configured.bundle, stop, **configured.deps)


def _assert_terminal(configured, state):
    assert configured.loads == [configured.config_path]
    listener, = state.sockets
    assert listener.fileno() == -1
    assert all(stream.fileno() == -1 for stream, _, _ in state.connections)
    assert configured.bundle.startup_resources.resources.resident.encoder._state == "closed"


def test_delivered_configured_answer_reaches_the_exact_borrowed_span(configured, monkeypatch):
    state = _observe_answer(configured, monkeypatch, "delivered")
    outcome = _serve(configured, state, monkeypatch, "delivered")
    assert (outcome.kind, outcome.reason) == (entry.proc.KIND_STOPPED, None)
    _assert_terminal(configured, state)
    handoff, = state.owned
    startup_pair, operation_pair = state.acquired
    assert startup_pair is configured.bundle.startup_resources.resources.pair
    assert operation_pair is state.pairs[0] and operation_pair is not startup_pair
    assert operation_pair.end is handoff.end is state.connections[0][2]
    assert operation_pair.end is not startup_pair.end
    assert state.reserves == [None] and configured.custody.pair is None
    assert configured.bundle.slots._active == configured.bundle.slots._answer_active == 0
    answer, excerpt = state.responses
    assert answer["request_id"] == state.connections[0][1]
    assert excerpt["request_id"] == state.connections[1][1] != answer["request_id"]
    assert state.span_calls[0] is state.connections[1][2] and state.span_calls[0] > handoff.end
    answer_delivery, span_delivery = state.deliveries
    assert answer_delivery is handoff.end and span_delivery is state.span_calls[0]
    _assert_literal_citation(configured, state, answer, excerpt)


def _assert_literal_citation(configured, state, answer, excerpt):
    assert answer["snapshot_id"] == excerpt["snapshot_id"]
    assert excerpt["snapshot_id"] == configured.selected.pointer.snapshot_id
    citation, = answer["citations"]
    expected, = citation["source_spans"]
    world = configured.fixture["world"]
    block = next(world[name] for name in ("ml_block", "alpha_block")
                 if world[name].block_id == expected["block_id"])
    assert excerpt["excerpt"] == block.text[expected["start"]:expected["end"]]
    assert excerpt["source_span"] == {**expected, "anchor": block.anchor}
    assert excerpt["revision_id"] == citation["document_revision"]
    assert excerpt["document_id"] == citation["document_id"]
    span_id = citation["source_path"].rsplit("/", 1)[1]
    address = addresses.read_source_address(state.registry, excerpt["revision_id"], span_id)
    assert type(address) is addresses.SourceAddressBinding and address.span_id == span_id
    assert set(configured.transport.results(OWNER)) == {answer["request_id"]}


@pytest.mark.parametrize(("case", "status", "code"), [
    ("unready", 503, "profile-unavailable"),
    ("full-slot", 429, "capacity-exhausted"),
    ("pending", 500, "route-internal"),
    ("clean-cutoff", 504, "deadline-exceeded"),
])
def test_configured_answer_keeps_the_owning_refusal(configured, monkeypatch, case, status, code):
    pending = _pending_pair(configured) if case in ("full-slot", "pending") else None
    if case == "full-slot":
        _occupy_answer_slot(configured)
    if case == "unready":
        configured.deps["profile"] = None
    state = _observe_answer(configured, monkeypatch, case)
    outcome = _serve(configured, state, monkeypatch, case)
    assert (outcome.kind, outcome.reason) == (entry.proc.KIND_STOPPED, None)
    _assert_terminal(configured, state)
    raw = entry_fixture._read_all(state.peers[0])
    head, body = raw.split(b"\r\n\r\n", 1)
    if status == 429:
        expected_head = (
            "HTTP/1.1 429 Too Many Requests\r\n"
            f"Content-Type: {entry_fixture.hpr.CONTENT_JSON}\r\n"
            f"Content-Length: {len(body)}\r\nConnection: close"
        ).encode("ascii")
        assert head == expected_head
    else:
        assert head + b"\r\n\r\n" == entry_fixture._head_bytes(
            status, entry_fixture.hpr.CONTENT_JSON, len(body),
        )
    payload = json.loads(body)
    assert payload["code"] == code and payload["request_id"] == state.connections[0][1]
    assert len(state.owned) == (0 if case == "unready" else 1)
    assert not state.span_calls
    assert configured.custody.pair is pending and not configured.custody._reservation.locked()
    assert configured.bundle.slots._answer_active == (1 if case == "full-slot" else 0)
    if case == "clean-cutoff":
        assert state.phases == ["attach", "settled"] and state.reserves == [None]
        assert len(state.acquired) == 2 and state.pairs[0].end is state.connections[0][2]
        _assert_pair_closed(state.pairs[0])
        assert state.registry.remaining == 1
    else:
        assert not state.pairs and not state.phases and len(state.acquired) == 1
        assert state.reserves == ([pending] if case == "pending" else [])
        assert configured.gateway.count(answer_fixture.RESPONSES_PATH) == 0
        if pending is not None:
            assert not pending.derived._closed and pending.derived._owner.fds
            configured.custody.retry_release()
            _assert_pair_closed(pending)


def test_configured_answer_interruption_clears_the_owned_frames(configured, monkeypatch):
    state = _observe_answer(configured, monkeypatch, "interruption")
    interruption = KeyboardInterrupt("bounded configured answer pin interruption")
    release_interruption = SystemExit("bounded configured answer close interruption")
    interrupted_closes = []
    real_close = stores._DerivedStore.close
    real_acquire = source_fixture.pin.PinOwner._acquire_admitted_online_route

    def interrupted(owner, *args, **kwargs):
        if configured.custody.pair is not None:
            assert configured.bundle.slots._answer_active == 1
            raise interruption
        return real_acquire(owner, *args, **kwargs)

    def close_derived(derived):
        pair = configured.custody.pair
        real_close(derived)
        if pair is not None and pair.derived is derived:
            interrupted_closes.append(derived)
            raise release_interruption

    monkeypatch.setattr(stores._DerivedStore, "close", close_derived)
    monkeypatch.setattr(source_fixture.pin.PinOwner, "_acquire_admitted_online_route", interrupted)
    with pytest.raises(KeyboardInterrupt) as caught:
        _serve(configured, state, monkeypatch, "interruption")
    assert caught.value is interruption
    _assert_terminal(configured, state)
    assert configured.bundle.slots._active == configured.bundle.slots._answer_active == 0
    assert not configured.custody._reservation.locked() and configured.custody.pair is None
    assert state.phases == ["attach", "settled"] and state.registry.remaining == 1
    assert interrupted_closes == [state.pairs[0].derived] and not state.deliveries
    assert entry_fixture._read_all(state.peers[0]) == b""
    expected = {
        "serve_private_serving_entry", "serve_private_serving_process",
        "serve_private_serving_turn", "serve_online_serving_connection", "_dispatch",
    }
    observed = set()
    trace = interruption.__traceback__
    while trace is not None:
        frame = trace.tb_frame
        if frame.f_code.co_name in expected:
            observed.add(frame.f_code.co_name)
            assert frame.f_locals["answer_store_custody"] is None
            assert frame.f_locals["store_roots"] is None
            assert "answer_stores" not in frame.f_locals or frame.f_locals["answer_stores"] is None
            assert all(value is not configured.custody for value in frame.f_locals.values())
        trace = trace.tb_next
    assert observed == expected


@pytest.mark.parametrize("case", ("foreign", "uninitialized", "partial-roots", "mismatched-root"))
def test_configured_answer_rejects_malformed_setup_before_startup(tmp_path, monkeypatch, case):
    _assert_malformed_setup(tmp_path, monkeypatch, case, "answer_store_custody")


@pytest.mark.parametrize(
    "case", ("foreign", "subclass", "uninitialized", "partial-roots", "mismatched-root"),
)
def test_configured_span_rejects_malformed_setup_before_startup(tmp_path, monkeypatch, case):
    _assert_malformed_setup(tmp_path, monkeypatch, case, "span_store_custody")


def _assert_malformed_setup(tmp_path, monkeypatch, case, holder_name):
    payload = entry_fixture._fixture_payload()
    payload["serving_store_roots"] = {
        "originals": "/originals", "derived": "/derived", "snapshots": "/snapshots",
    }
    app = entry_fixture._write_fixture(tmp_path, "answer-custody.json", payload)
    nominal = (stores.AnswerStoreCustody if holder_name == "answer_store_custody"
               else stores.RetainedSpanStoreCustody)
    custody = nominal()
    root = "/snapshots"
    if case == "foreign":
        custody = stores.SearchStoreCustody()
    elif case == "subclass":
        class DerivedHolder(nominal):
            pass
        custody = DerivedHolder()
    elif case == "uninitialized":
        custody = object.__new__(nominal)
    elif case == "partial-roots":
        real_load = entry_fixture.cfg.load_config

        def load(path):
            app = real_load(path)
            partial = entry_fixture.cfg.ServingStoreRootsConfig.model_construct(
                originals="/originals", snapshots="/snapshots",
            )
            return app.model_copy(update={"serving_store_roots": partial})

        monkeypatch.setattr(entry_fixture.cfg, "load_config", load)
    else:
        root = "/different"

    def unexpected(*args, **kwargs):
        pytest.fail("the malformed answer option reached startup or listener work")

    monkeypatch.setattr(entry.psop, "observe_startup_snapshot_policy", unexpected)
    monkeypatch.setattr(entry.pse.ServingResidentEncoder, "acquire", unexpected)
    monkeypatch.setattr(entry.startup_lease, "_lease_startup_source_bindings", unexpected)
    monkeypatch.setattr(entry.proc, "serve_private_serving_process", unexpected)
    startup = entry_fixture._startup()
    resources = entry_fixture._startup_resource_form(
        tmp_path / "synthetic-encoder.json", startup.startup_end,
    )
    views = entry.PrivateServingStartupSourceViews(resources, 10, 1)
    outcome = entry_fixture._entry(
        app, entry_fixture._StopState(), startup_selection=startup, startup_resources=views,
        revision_bindings=None, store_root=root, **{holder_name: custody},
    )
    assert outcome == entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)


def _observe_span(configured, answer, monkeypatch, case):
    custody = stores.RetainedSpanStoreCustody()
    configured.deps["span_store_custody"] = custody
    bundle = configured.bundle
    roots = bundle.prepared.roots
    span = SimpleNamespace(
        custody=custody, operations=[], active=None, pairs=[], answers=answer,
        uncertain_fds=[], fault=KeyboardInterrupt("bounded historical pin interruption"),
        close_fault=SystemExit("bounded historical close interruption"),
        defer_close=case == "pending", confirmations=[],
    )
    answer.span_proof = span
    real_span = connection.pssp.read_online_serving_source_span_owned_pair
    real_admit = historical.hiso._admit_owned_historical_source
    real_terminal = historical.hiso._terminal_historical_source_release
    real_capture = bundle.reader.capture
    real_reserve = custody.reserve
    real_attach = custody.attach
    real_settle = custody.settle
    real_confirm = custody._confirmed_clean
    real_original_close = stores._OriginalStore.close
    real_derived_close = stores._DerivedStore.close
    real_close_fd = os.close
    real_pin_start = source_fixture.pin.SourceOnlyPinOwner._acquire_admitted_historical_source
    real_pin_close = source_fixture.pin.SourceOnlyPinOwner.close
    real_admit_slot = entry_fixture.sots.admit_serving_operation

    def execute(handoff, registry, pair, original_root, derived_root, publication_root, reader,
                **kwargs):
        assert registry is answer.registry and pair is None
        assert original_root is roots.originals and derived_root is roots.derived
        assert publication_root is roots.snapshots and reader is bundle.reader
        assert kwargs["store_custody"] is custody and bundle.slots._active == 0
        assert kwargs["end"] is handoff.end is answer.connections[-1][2]
        assert kwargs["request_id"] == answer.connections[-1][1]
        assert handoff.route_admission is None and handoff.consumed_prefix_bytes == 0
        operation = SimpleNamespace(
            end=handoff.end, request_id=kwargs["request_id"], events=[], captures=0,
            authorization=None, pair=None, confirmed=None,
        )
        span.operations.append(operation)
        span.active = operation
        try:
            return real_span(
                handoff, registry, pair, original_root, derived_root, publication_root,
                reader, **kwargs,
            )
        finally:
            span.active = None

    def admit(*args, **kwargs):
        operation = span.active
        assert kwargs["end"] is operation.end
        admission, authorization = real_admit(*args, **kwargs)
        assert authorization is admission.authorization and authorization._end is operation.end
        assert authorization.selection.generation == 2
        assert authorization.principal_id == source_fixture.journey.SOURCE_PRINCIPAL
        assert admission.selector.snapshot_id == configured.selected.pointer.snapshot_id
        operation.events.append("authorized")
        operation.authorization = authorization
        return admission, authorization

    def capture(*args, **kwargs):
        if span.active is not None:
            span.active.captures += 1
        return real_capture(*args, **kwargs)

    def reserve():
        assert span.active.events == ["authorized"]
        span.active.events.append("reserve")
        return real_reserve()

    def attach(pair):
        operation = span.active
        assert operation.events == ["authorized", "reserve"]
        assert pair.end is operation.end and pair.original is pair.derived is None
        assert not pair._claimed and bundle.slots._active == 0
        operation.pair = pair
        operation.events.append("attach")
        span.pairs.append(pair)
        return real_attach(pair)

    def terminal(admission, authorization, end):
        operation = span.active
        assert end is operation.end and authorization is operation.authorization
        assert operation.events[-1] == "pin-closed"
        real_terminal(admission, authorization, end)
        operation.events.append("terminal")

    def confirm(pair):
        if case == "later-retry":
            span.confirmations.append(pair)
            if len(span.confirmations) == 1:
                raise OSError("bounded span settlement observation fault")
        return real_confirm(pair)

    def settle():
        operation = span.active
        pair = operation.pair
        assert pair is custody.pair
        assert operation.events[-2:] == ["derived-close", "original-close"]
        operation.confirmed = real_settle()
        operation.events.append("settled")
        if case == "later-retry":
            assert operation.confirmed is False and custody.pair is pair
            _assert_pair_closed(pair)
            custody.retry_release()
            assert span.confirmations == [pair, pair] and custody.pair is None
        return operation.confirmed

    def original_close(owner):
        pair = custody.pair
        if span.active is not None and pair is not None and owner is pair.original:
            span.active.events.append("original-close")
        return real_original_close(owner)

    def derived_close(owner):
        pair = custody.pair
        if span.active is None or pair is None or owner is not pair.derived:
            return real_derived_close(owner)
        span.active.events.append("derived-close")
        if span.defer_close:
            with owner._read_guard:
                return real_derived_close(owner)
        if case != "interruption":
            return real_derived_close(owner)
        target = min(owner._owner.fds)

        def bounded_close(fd):
            if fd == target:
                real_close_fd(fd)
                span.uncertain_fds.append(fd)
                raise span.close_fault
            return real_close_fd(fd)

        with monkeypatch.context() as patch:
            patch.setattr(os, "close", bounded_close)
            return real_derived_close(owner)

    def pin_start(*args, **kwargs):
        if case == "interruption" and span.active is not None:
            raise span.fault
        return real_pin_start(*args, **kwargs)

    def pin_close(owner):
        result = real_pin_close(owner)
        if span.active is not None:
            assert owner.state == "CLOSED"
            span.active.events.append("pin-closed")
        return result

    def clock():
        operation = span.active
        if operation is not None and operation.events[-1:] == ["settled"]:
            operation.events.append("final-cutoff")
            if case == "cutoff":
                return operation.end
        return time.monotonic()

    def admit_slot(*args, **kwargs):
        assert span.active is None, "the span fixture reached serving slot admission"
        return real_admit_slot(*args, **kwargs)

    def retry_pending():
        span.defer_close = False
        if custody.pair is not None and not span.uncertain_fds:
            custody.retry_release()

    configured.cleanup.callback(retry_pending)
    monkeypatch.setattr(connection.pssp, "read_online_serving_source_span_owned_pair", execute)
    monkeypatch.setattr(historical.hiso, "_admit_owned_historical_source", admit)
    monkeypatch.setattr(historical.hiso, "_terminal_historical_source_release", terminal)
    monkeypatch.setattr(bundle.reader, "capture", capture)
    monkeypatch.setattr(custody, "reserve", reserve)
    monkeypatch.setattr(custody, "attach", attach)
    monkeypatch.setattr(custody, "_confirmed_clean", confirm)
    monkeypatch.setattr(custody, "settle", settle)
    monkeypatch.setattr(stores._OriginalStore, "close", original_close)
    monkeypatch.setattr(stores._DerivedStore, "close", derived_close)
    monkeypatch.setattr(
        source_fixture.pin.SourceOnlyPinOwner, "_acquire_admitted_historical_source", pin_start,
    )
    monkeypatch.setattr(source_fixture.pin.SourceOnlyPinOwner, "close", pin_close)
    monkeypatch.setattr(historical, "time", SimpleNamespace(monotonic=clock))
    monkeypatch.setattr(entry_fixture.sots, "admit_serving_operation", admit_slot)
    span.retry_pending = retry_pending
    return span


def test_delivered_configured_answer_reaches_the_exact_owned_span(configured, monkeypatch):
    state = _observe_answer(configured, monkeypatch, "delivered")
    observed = _observe_span(configured, state, monkeypatch, "delivered")
    outcome = _serve(configured, state, monkeypatch, "delivered")
    assert (outcome.kind, outcome.reason) == (entry.proc.KIND_STOPPED, None)
    _assert_terminal(configured, state)
    startup_pair, answer_pair, span_pair = state.acquired
    assert len({startup_pair, answer_pair, span_pair}) == 3
    assert startup_pair is configured.bundle.startup_resources.resources.pair
    assert startup_pair.end is configured.bundle.prepared.startup_end
    answer, excerpt = state.responses
    operation, = observed.operations
    assert answer_pair.end is state.owned[0].end is state.connections[0][2]
    assert span_pair is operation.pair is observed.pairs[0]
    assert span_pair.end is operation.end is state.connections[1][2]
    assert span_pair.end > answer_pair.end and span_pair.end is not startup_pair.end
    assert answer["request_id"] == state.connections[0][1]
    assert excerpt["request_id"] == operation.request_id != answer["request_id"]
    assert not state.span_calls
    assert state.deliveries[0] is answer_pair.end and state.deliveries[1] is span_pair.end
    assert operation.events == [
        "authorized", "reserve", "attach", "pin-closed", "terminal",
        "derived-close", "original-close", "settled", "final-cutoff",
    ]
    assert operation.confirmed is True and observed.custody.pair is None
    assert configured.custody.pair is None and not observed.custody._reservation.locked()
    assert configured.bundle.slots._active == configured.bundle.slots._answer_active == 0
    for pair in state.acquired:
        _assert_pair_closed(pair)
    _assert_literal_citation(configured, state, answer, excerpt)


@pytest.mark.parametrize("case", ("miss-denied", "pending", "cutoff", "later-retry"))
def test_configured_span_refusal_keeps_the_existing_owner(configured, monkeypatch, case):
    plan = {
        "miss-denied": (("miss", 404), ("denied", 404)),
        "pending": (("allowed", 404), ("allowed", 404)),
        "cutoff": (("allowed", 504),),
        "later-retry": (("allowed", 404),),
    }[case]
    state = _observe_answer(configured, monkeypatch, "delivered")
    observed = _observe_span(configured, state, monkeypatch, case)
    outcome = _serve(configured, state, monkeypatch, "delivered", plan)
    assert (outcome.kind, outcome.reason) == (entry.proc.KIND_STOPPED, None)
    _assert_terminal(configured, state)
    assert configured.custody.pair is None and not observed.custody._reservation.locked()
    assert configured.bundle.slots._active == 0 and not state.span_calls
    assert len(state.acquired) == 2 + len(observed.pairs)
    assert len(observed.operations) == len(plan)
    answer, *refusals = state.responses
    assert answer["status"] == "answered" and len(refusals) == len(plan)
    for operation, response, (stream, request_id, end) in zip(
        observed.operations, refusals, state.connections[1:], strict=True,
    ):
        assert operation.end is end and stream.fileno() == -1
        assert operation.request_id == request_id == response["request_id"]
        expected = (
            ("deadline-exceeded", "deadline exceeded") if case == "cutoff"
            else ("source-unavailable", "resource unavailable")
        )
        assert (response["code"], response["message"]) == expected
        assert response.keys() == {"request_id", "code", "message"}
    if case == "miss-denied":
        miss, denied = observed.operations
        assert (miss.captures, denied.captures) == (0, 1)
        assert not observed.pairs and observed.custody.pair is None
        assert not miss.events and not denied.events
    elif case == "pending":
        pair, = observed.pairs
        first, later = observed.operations
        assert first.pair is pair and first.confirmed is False
        assert later.pair is None and later.events == ["authorized", "reserve"]
        assert observed.custody.pair is pair and pair.end is first.end
        assert pair.original._closed and not pair.original._owner.fds
        assert not pair.derived._closed and pair.derived._owner.fds
        observed.retry_pending()
        assert observed.custody.pair is None
        _assert_pair_closed(pair)
    else:
        pair, = observed.pairs
        operation, = observed.operations
        assert operation.pair is pair and pair.end is operation.end
        assert observed.custody.pair is None
        _assert_pair_closed(pair)
        if case == "cutoff":
            assert operation.confirmed is True and operation.events[-1] == "final-cutoff"
        else:
            assert operation.confirmed is False and observed.confirmations == [pair, pair]


def test_configured_span_interruption_keeps_the_uncertain_pair(configured, monkeypatch):
    state = _observe_answer(configured, monkeypatch, "delivered")
    observed = _observe_span(configured, state, monkeypatch, "interruption")
    with pytest.raises(KeyboardInterrupt) as caught:
        _serve(configured, state, monkeypatch, "delivered", (("allowed", 200),))
    assert caught.value is observed.fault
    _assert_terminal(configured, state)
    assert configured.bundle.slots._active == 0 and configured.custody.pair is None
    assert len(state.deliveries) == 1 and entry_fixture._read_all(state.peers[-1]) == b""
    operation, = observed.operations
    pair, = observed.pairs
    assert pair is operation.pair is observed.custody.pair and pair.end is operation.end
    assert operation.events[-3:] == ["derived-close", "original-close", "settled"]
    assert operation.confirmed is False and not observed.custody._reservation.locked()
    assert pair.derived._owner.unknown == set(observed.uncertain_fds) and observed.uncertain_fds
    _assert_pair_closed(pair)
    with pytest.raises(stores.StorePairError):
        observed.custody.retry_release()
    assert observed.custody.pair is pair
    assert pair.derived._owner.unknown == set(observed.uncertain_fds)
    forwarders = {
        "serve_private_serving_entry", "serve_private_serving_process",
        "serve_private_serving_turn", "serve_online_serving_connection", "_dispatch",
    }
    names = set()
    trace = observed.fault.__traceback__
    while trace is not None:
        frame = trace.tb_frame
        if frame.f_code.co_name in forwarders:
            names.add(frame.f_code.co_name)
            assert frame.f_locals["span_store_custody"] is None
            assert frame.f_locals["store_roots"] is None
            assert frame.f_locals.get("span_options") is None
            assert frame.f_locals.get("span_stores") is None
            assert all(value is not observed.custody for value in frame.f_locals.values())
        trace = trace.tb_next
    assert names == forwarders
