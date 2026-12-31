"""Bounded configured serving entry witnesses for the caller-held
search store custody (objective 014,
PAR-014-CONFIGURED-SEARCH-CUSTODY-FORWARDING-A).

One real synthetic loopback search over the composed configured
entry: the same caller-held custodian, the exact configured
serving-store roots of the one loaded configuration and one
original accepted end reaching the reviewed connected search
leaf, whose successful turn closes its real stores before the
staged response leaves, releases the slot and leaves the
custodian empty, with health and readiness on their existing
dedicated paths.  The bounded ordinary close-entry fault keeps
the existing generic refusal with one independently closed
companion, the exact pending pair reachable from the caller and
no search response bytes; the second ready search with the
pending pair receives the existing generic row before any
second slot, rerank binding or typed open; the unready search
with the same pair keeps the existing profile-unavailable
result before any custody reservation; and after the actual
stopped process return the explicit quiescent caller retry
closes only the supported known-open state, preserving the
exact earlier interruption priority, while an uncertain
numeric close retains its uncertainty.  All synthetic and
offline: the owned loopback session over the controlled
synthetic worker and the cached synthetic CPU fixture are the
only execution.  Bounded pytest in owned scratch: wall 120 s,
CPU 60 s, address space 1 GiB, one thread.  Baseline NOT_RUN.
DHA NONE.
"""
from dataclasses import replace
import json
import socket

import pytest

import test_private_online_serving_entry as entry_fixture
import test_private_online_serving_search as serving
import test_private_online_serving_search_store_pair as pair_fixture
from test_private_online_search_owner import (  # noqa: F401
    search_owner_world,
    short_titled_product,
)
from test_rerank_normal_composition import OWNER

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_http_response_delivery as hrd
from slaif_raggedized_helper import private_online_listener as pol
from slaif_raggedized_helper import private_online_serving_process as proc
from slaif_raggedized_helper import private_online_serving_response as psrv
from slaif_raggedized_helper import private_online_serving_search as pss
from slaif_raggedized_helper import private_online_serving_slots as sots
from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper import raw_snapshot_query as query


def _search_request_body():
    # The exact test-side wire of one bounded search request over
    # the journey's own admitted policy world.
    body = json.dumps(serving._search_doc()).encode("utf-8")
    return (
        entry_fixture._raw_head(
            "POST", "/v1/search",
            [(b"Host", b"synthetic-014"),
             (b"Authorization", b"Bearer " + serving.SUPPLIED),
             (b"Content-Length", str(len(body)).encode("ascii"))])
        + body)


def _refusal_wire(status, code, message, request_id):
    # The independent refusal document oracle: the exact complete
    # bounded JSON refusal document bytes the reviewed renderer
    # produces, under the exact finite head.
    doc = json.dumps(
        {"code": code, "message": message, "request_id": request_id},
        ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return (entry_fixture._head_bytes(
        status, hpr.CONTENT_JSON, len(doc)), doc)


def _read_wire(peer):
    # The one complete response on the wire: the exact finite
    # head and the complete body.
    raw = entry_fixture._read_all(peer)
    head, body = raw.split(b"\r\n\r\n", 1)
    return head + b"\r\n\r\n", body


def _world(tmp_path, monkeypatch, fx, name):
    # The genuine synthetic retained-evidence world of the
    # configured custody witnesses: the custody world's exact
    # native definition and warmed synthetic reranker with its
    # prepared retained runtime, one genuine current-policy world
    # over the held publication's exact admitted membership pairs
    # and the matching configured online observations.
    (original_root, derived_root, observed, runtime, definition,
     collaborator, transport, client, prepared) = pair_fixture._custody_world(
        tmp_path, monkeypatch, fx, name)
    _policy_root, _policy_payload, reader, counts = serving._policy(
        tmp_path, monkeypatch, fx, name + "-policy")
    selected, snapshot, gateway, profile, fallback = (
        serving._ready_connected_facts(fx["final1"], 1))
    payload = entry_fixture._startup_fixture_payload()
    payload["serving_store_roots"] = {
        "originals": original_root, "derived": derived_root,
        "snapshots": str(fx["root"]),
    }
    payload["serving_process"].update(
        accept_wait_seconds=2.0, operation_duration_seconds=28.0)
    config_path = entry_fixture._write_fixture(
        tmp_path, "configured-search-custody-" + name + ".json",
        payload)
    loaded_config = cfg.RaggedizedConfig.model_validate(payload)
    assert (loaded_config.serving_store_roots
            and loaded_config.serving_store_roots.snapshots
            == str(fx["root"]))
    return dict(
        original_root=original_root, derived_root=derived_root,
        observed=observed, runtime=runtime, definition=definition,
        collaborator=collaborator, transport=transport, client=client,
        prepared=prepared, reader=reader, counts=counts,
        selected=selected, snapshot=snapshot, gateway=gateway,
        profile=profile, fallback=fallback,
        config_path=str(config_path),
        loaded_config=loaded_config)


def _instrument(monkeypatch, world, fx, custody, queue, *, profile=None,
                trace_closes=True):
    # The bounded journey spies: the one normal load, the process
    # forwarding record, the leaf call record, the typed opens,
    # the rerank bindings, the store close order, the route stage
    # and the delivery, the real bootstrap handing the first
    # queued request to the listener and the serial turn driver
    # sending the next queued request or the trusted stop.
    deps = dict(
        reader=world["reader"],
        slots=sots.ServingOperationSlots(2, 1),
        originals=fx["d"]["store"], derived=fx["d"]["derived"],
        store_root=str(fx["root"]), encoder=fx["encoder"],
        composition=world["prepared"],
        expected_snapshot_id=fx["final1"], expected_generation=1,
        owners=serving._owners(fx["d"]), grants=serving.GRANTS_OK,
        template_id=serving.TEMPLATE_ID, policy=serving.POLICY,
        policy_observation=lambda: serving.POLICY,
        selection=world["selected"], snapshot=world["snapshot"],
        gateway=world["gateway"],
        profile=profile if profile is not None else world["profile"],
        default_result_count=4,
        max_result_count=serving.MAX_RESULT_COUNT,
        supported_retrieval_modes=serving.MODES,
        supported_response_languages=serving.LANGUAGES,
        byte_ceiling=serving.BYTE_CEILING,
        body_cap_bytes=serving.BYTE_CEILING,
        store_custody=custody)
    loads = []
    entry_fixture._load_spy(monkeypatch, loads)
    loaded_configs = []
    entry_load = cfg.load_config

    def capture_load(path):
        loaded = entry_load(path)
        loaded_configs.append(loaded)
        return loaded

    monkeypatch.setattr(cfg, "load_config", capture_load)
    process_kwargs = {}
    real_process = proc.serve_private_serving_process

    def record_process(*args, **kwargs):
        process_kwargs.update(kwargs)
        return real_process(*args, **kwargs)

    monkeypatch.setattr(proc, "serve_private_serving_process",
                        record_process)
    leaf_calls = []
    real_leaf = pss._execute_connected_serving_search_operation

    def record_leaf(*args, **kwargs):
        leaf_calls.append((args, kwargs))
        return real_leaf(*args, **kwargs)

    monkeypatch.setattr(
        pss, "_execute_connected_serving_search_operation", record_leaf)
    opens = []
    pair_fixture._observe_opens(monkeypatch, opens)
    binds = []
    real_bind = query._bind_retained_rerank_composition

    def record_bind(value, request_id, operation_end):
        binds.append(operation_end)
        return real_bind(value, request_id, operation_end)

    monkeypatch.setattr(query, "_bind_retained_rerank_composition",
                        record_bind)
    events = []
    real_wire_stage = serving.psw.stage_search_response_wire

    def trace_wire_stage(response, byte_ceiling):
        events.append("wire-stage")
        return real_wire_stage(response, byte_ceiling)

    monkeypatch.setattr(serving.psw, "stage_search_response_wire",
                        trace_wire_stage)
    if trace_closes:
        real_derived_close = stores._DerivedStore.close
        real_original_close = stores._OriginalStore.close

        def trace_derived_close(self):
            events.append("derived-close")
            return real_derived_close(self)

        def trace_original_close(self):
            events.append("original-close")
            return real_original_close(self)

        monkeypatch.setattr(stores._DerivedStore, "close",
                            trace_derived_close)
        monkeypatch.setattr(stores._OriginalStore, "close",
                            trace_original_close)
    real_route_stage = psrv.stage_serving_route_response

    def trace_route_stage(request_id, outcome, **kwargs):
        events.append("route-stage")
        return real_route_stage(request_id, outcome, **kwargs)

    monkeypatch.setattr(psrv, "stage_serving_route_response",
                        trace_route_stage)
    real_delivery = hrd.deliver_staged_http_response

    def trace_delivery(staged, stream, **kwargs):
        events.append("delivery")
        return real_delivery(staged, stream, **kwargs)

    monkeypatch.setattr(hrd, "deliver_staged_http_response",
                        trace_delivery)
    stop = entry_fixture._StopState()
    queue = list(queue)
    listeners = []
    peers = []
    real_bootstrap = pol.bootstrap_private_listener

    def send(listener, message):
        peer = socket.create_connection(listener.getsockname(),
                                        timeout=2)
        peers.append(peer)
        peer.sendall(message)

    def bootstrap(*args):
        listener = real_bootstrap(*args)
        listeners.append(listener)
        if queue:
            send(listener, queue.pop(0))
        else:
            stop.requested = True
        return listener

    monkeypatch.setattr(pol, "bootstrap_private_listener", bootstrap)
    real_turn = turn.serve_private_serving_turn

    def turn_spy(listener, **kwargs):
        outcome = real_turn(listener, **kwargs)
        if queue:
            send(listener, queue.pop(0))
        else:
            stop.requested = True
        return outcome

    monkeypatch.setattr(turn, "serve_private_serving_turn", turn_spy)
    return dict(deps=deps, slots=deps["slots"], loads=loads,
                loaded_configs=loaded_configs,
                process_kwargs=process_kwargs, leaf_calls=leaf_calls,
                opens=opens, binds=binds, events=events,
                stop=stop, listeners=listeners, peers=peers)


def _closed_peers(peers):
    for peer in peers:
        peer.close()


def test_configured_search_custody_reaches_the_leaf_over_real_loopback(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    # One real configured synthetic loopback search: the same
    # caller-held custodian, the exact admitted roots and one
    # original accepted end reach the reviewed leaf, the
    # successful turn closes its actual stores before the staged
    # response leaves, releases the slot and leaves the custodian
    # empty, and health and readiness use their existing
    # dedicated paths.
    fx = search_owner_world
    world = _world(tmp_path, monkeypatch, fx, "cfg-custody")
    inst = None
    try:
        custody = stores.SearchStoreCustody()
        created_pairs = []
        real_acquire = stores.ExistingStorePair.acquire

        def record_acquire(self, original_root, derived_root):
            created_pairs.append(self)
            return real_acquire(self, original_root, derived_root)

        monkeypatch.setattr(stores.ExistingStorePair, "acquire",
                            record_acquire)
        inst = _instrument(
            monkeypatch, world, fx, custody,
            [_search_request_body(), entry_fixture._health_head(),
             entry_fixture._ready_head()])
        outcome = entry_fixture._entry(
            world["config_path"], inst["stop"], **inst["deps"])
        assert type(outcome) is proc.PrivateServingProcessOutcome
        assert (outcome.kind, outcome.reason) == (proc.KIND_STOPPED, None)
        assert inst["loads"] == [world["config_path"]]
        assert inst["stop"].observations == 4
        # The configured branch: the exact custodian and the exact
        # configured roots of the one loaded configuration reach
        # the process and the leaf; the borrowed handles are
        # replaced by the absent form on the search branch only.
        process_kwargs = inst["process_kwargs"]
        assert process_kwargs["store_custody"] is custody
        entry_loaded = inst["loaded_configs"][0]
        assert (entry_loaded.serving_store_roots
                == world["loaded_config"].serving_store_roots)
        assert (process_kwargs["store_roots"]
                is entry_loaded.serving_store_roots)
        assert process_kwargs["store_root"] == str(fx["root"])
        assert len(inst["leaf_calls"]) == 1
        _leaf_args, leaf_kwargs = inst["leaf_calls"][0]
        assert leaf_kwargs["store_custody"] is custody
        assert (leaf_kwargs["store_roots"]
                is entry_loaded.serving_store_roots)
        assert leaf_kwargs["originals"] is None
        assert leaf_kwargs["derived"] is None
        assert leaf_kwargs["store_root"] == str(fx["root"])
        assert leaf_kwargs["composition"] is world["prepared"]
        assert leaf_kwargs["slots"] is inst["slots"]
        # The real search under the exact admitted roots and the
        # leaf's captured operation end, with one rerank binding.
        leaf_end = leaf_kwargs["end"]
        assert inst["opens"] == [
            ("open-original", world["original_root"], leaf_end),
            ("open-derived", world["derived_root"], leaf_end)]
        assert inst["binds"] == [leaf_end]
        # The successful turn stages the complete search wire,
        # closes its real stores before the staged response
        # leaves, releases the slot and leaves the custodian
        # empty.
        assert inst["events"] == [
            "wire-stage", "derived-close", "original-close",
            "route-stage", "delivery", "delivery", "delivery"]
        # The search delivery is the first of the three: the two
        # dedicated health and readyz status responses leave over
        # the same reviewed delivery owner without another route
        # stage.
        assert len(created_pairs) == 1
        attached = created_pairs[0]
        assert attached.end is leaf_end
        assert custody.pair is None
        assert attached.original._closed is True
        assert attached.derived._closed is True
        assert (attached.original._owner.fds
                == attached.derived._owner.fds == set())
        assert inst["slots"]._active == 0
        assert inst["slots"]._live == set()
        # The wire: the complete original-source search bytes,
        # then the two dedicated status responses.
        head, body = _read_wire(inst["peers"][0])
        assert head == entry_fixture._head_bytes(
            200, hpr.CONTENT_JSON, len(body))
        document = json.loads(body)
        request_id = document["request_id"]
        assert len(request_id) == 32
        assert request_id == request_id.lower()
        assert document["request_id"] == request_id
        assert document["status"] == "success"
        assert document["snapshot_id"] == fx["final1"]
        assert document["retrieval_mode"] == serving.sor.MODE_RERANKED
        assert document["degraded"] is False
        assert [(hit["document_id"], hit["rerank_score"])
                for hit in document["hits"]] == [("a", 0.5), ("c", 0.25)]
        assert _read_wire(inst["peers"][1]) == (
            entry_fixture._head_bytes(200, hpr.CONTENT_STATUS, 5),
            b"alive")
        assert _read_wire(inst["peers"][2]) == (
            entry_fixture._head_bytes(200, hpr.CONTENT_STATUS, 5),
            b"ready")
        # Two genuine captures in the journey: the search input
        # admission and the one readiness policy observation under
        # the same trusted reader.
        assert world["counts"]["capture"] == 2
        assert len(world["collaborator"].starts) == 1
        assert world["collaborator"].starts[0].wire.request_id == request_id
        assert set(world["transport"].results(OWNER)) == {request_id}
        assert world["transport"].live_operations() == ()
        assert inst["listeners"][0].fileno() == -1
    finally:
        if inst is not None:
            _closed_peers(inst["peers"])
        world["client"].close()
        world["transport"].close()


def test_configured_search_custody_pending_pair_latches_and_retries(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    # The bounded ordinary close-entry fault withholds the
    # successful bytes, keeps the existing generic refusal with
    # one independently closed companion and the exact pending
    # pair reachable from the caller; the second ready search
    # with the pair receives the existing generic row before any
    # second slot, rerank binding or typed open; the unready
    # search with the pair keeps the existing
    # profile-unavailable result before any custody reservation;
    # and the explicit quiescent caller retry after the actual
    # stopped process return closes only the supported
    # known-open state, preserving the exact earlier
    # interruption priority.
    fx = search_owner_world
    world = _world(tmp_path, monkeypatch, fx, "cfg-custody-pending")
    insts = []
    try:
        custody = stores.SearchStoreCustody()
        created_pairs = []
        real_acquire = stores.ExistingStorePair.acquire

        def record_acquire(self, original_root, derived_root):
            created_pairs.append(self)
            return real_acquire(self, original_root, derived_root)

        monkeypatch.setattr(stores.ExistingStorePair, "acquire",
                            record_acquire)
        busy = {}
        close_attempts = []
        close_fault = {}
        real_derived_close = stores._DerivedStore.close
        real_original_close = stores._OriginalStore.close

        def derived_close(self):
            pair = created_pairs[-1]
            if self is pair.derived:
                close_attempts.append(("derived", self._closed))
                if "interrupt" in close_fault:
                    raise close_fault["interrupt"]
                if (len(created_pairs) == 1
                        and not pair.original._closed
                        and pair not in busy):
                    busy[pair] = self._read_guard
                    assert busy[pair].acquire(blocking=False)
            return real_derived_close(self)

        def original_close(self):
            pair = created_pairs[-1]
            if self is pair.original:
                close_attempts.append(("original", self._closed))
            return real_original_close(self)

        monkeypatch.setattr(stores._DerivedStore, "close", derived_close)
        monkeypatch.setattr(stores._OriginalStore, "close", original_close)
        # Run A: the bounded ordinary close-entry fault keeps the
        # existing generic refusal with one independently closed
        # companion, the exact pending pair reachable from the
        # caller and no search response bytes.
        inst = _instrument(monkeypatch, world, fx, custody,
                           [_search_request_body()],
                           trace_closes=False)
        insts.append(inst)
        outcome = entry_fixture._entry(
            world["config_path"], inst["stop"], **inst["deps"])
        assert type(outcome) is proc.PrivateServingProcessOutcome
        assert (outcome.kind, outcome.reason) == (proc.KIND_STOPPED, None)
        assert inst["events"] == [
            "wire-stage", "route-stage", "delivery"]
        leaf_end = inst["leaf_calls"][0][1]["end"]
        assert inst["opens"] == [
            ("open-original", world["original_root"], leaf_end),
            ("open-derived", world["derived_root"], leaf_end)]
        assert len(inst["binds"]) == 1
        head, body = _read_wire(inst["peers"][0])
        request_id = json.loads(body)["request_id"]
        expected_head, expected_doc = _refusal_wire(
            500, "route-internal", "internal route failure", request_id)
        assert body == expected_doc and head == expected_head
        assert len(created_pairs) == 1
        attached = created_pairs[0]
        assert custody.pair is attached
        assert attached.original._closed is True
        assert attached.original._owner.fds == set()
        assert attached.derived._closed is False
        assert len(attached.derived._owner.fds) == 5
        assert inst["slots"]._active == 0
        # Run B: the second ready search with the pending pair
        # receives the existing generic row before any second
        # slot, rerank binding or typed open.
        reserve_calls = 0
        real_reserve = custody.reserve

        def reserve_spy():
            nonlocal reserve_calls
            reserve_calls += 1
            return real_reserve()

        monkeypatch.setattr(custody, "reserve", reserve_spy)
        inst_b = _instrument(monkeypatch, world, fx, custody,
                             [_search_request_body()],
                             trace_closes=False)
        insts.append(inst_b)
        outcome_b = entry_fixture._entry(
            world["config_path"], inst_b["stop"], **inst_b["deps"])
        assert type(outcome_b) is proc.PrivateServingProcessOutcome
        assert (outcome_b.kind, outcome_b.reason) == (
            proc.KIND_STOPPED, None)
        head_b, body_b = _read_wire(inst_b["peers"][0])
        request_id_b = json.loads(body_b)["request_id"]
        expected_head_b, expected_doc_b = _refusal_wire(
            500, "route-internal", "internal route failure",
            request_id_b)
        assert body_b == expected_doc_b and head_b == expected_head_b
        assert reserve_calls == 1
        assert inst_b["opens"] == []
        assert inst_b["binds"] == []
        assert len(created_pairs) == 1
        assert inst_b["slots"]._active == 0
        assert custody.pair is attached
        # Run C: the unready search with the same pair keeps the
        # existing profile-unavailable result before any custody
        # reservation.
        stale_profile = replace(world["profile"], epoch=2)
        inst_c = _instrument(monkeypatch, world, fx, custody,
                             [_search_request_body()],
                             profile=stale_profile, trace_closes=False)
        insts.append(inst_c)
        outcome_c = entry_fixture._entry(
            world["config_path"], inst_c["stop"], **inst_c["deps"])
        assert type(outcome_c) is proc.PrivateServingProcessOutcome
        assert (outcome_c.kind, outcome_c.reason) == (
            proc.KIND_STOPPED, None)
        head_c, body_c = _read_wire(inst_c["peers"][0])
        request_id_c = json.loads(body_c)["request_id"]
        expected_head_c, expected_doc_c = _refusal_wire(
            503, "profile-unavailable", "serving profile unavailable",
            request_id_c)
        assert body_c == expected_doc_c and head_c == expected_head_c
        assert reserve_calls == 1
        assert inst_c["opens"] == []
        assert inst_c["binds"] == []
        assert len(created_pairs) == 1
        assert inst_c["slots"]._active == 0
        assert custody.pair is attached
        # The explicit quiescent caller retry after the actual
        # stopped process return: the exact earlier interruption
        # keeps its priority with the reservation still released,
        # and the confirmed cleanup closes only the supported
        # known-open state and frees only the same held pair.
        interrupt = KeyboardInterrupt("custody-retry-interruption")
        close_fault["interrupt"] = interrupt
        with pytest.raises(KeyboardInterrupt) as caught:
            custody.retry_release()
        assert caught.value is interrupt
        assert custody.pair is attached
        assert attached.original._closed is True
        assert attached.derived._closed is False
        close_fault.pop("interrupt")
        # The reservation still released over the quiescent custody
        # after the interruption: the nonblocking acquisition
        # succeeds, and the retained pair still refuses the new
        # reserve under the acquired reservation.
        assert custody._reservation.acquire(blocking=False)
        custody._reservation.release()
        with pytest.raises(stores.StorePairError):
            custody.reserve()
        assert custody.pair is attached
        busy[attached].release()
        custody.retry_release()
        assert custody.pair is None
        assert attached.derived._closed is True
        assert attached.derived._owner.fds == set()
        assert attached.derived._owner.unknown == set()
        assert close_attempts == [
            ("derived", False), ("original", False),
            ("derived", False), ("original", True),
            ("derived", False), ("original", True),
        ]
    finally:
        for inst in insts:
            _closed_peers(inst["peers"])
        world["client"].close()
        world["transport"].close()


def test_configured_search_custody_uncertain_close_keeps_its_uncertainty(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    # The uncertain numeric close of the derived handle retains
    # its uncertainty: the existing generic refusal keeps the
    # pending pair latched on the caller-held custodian, and the
    # quiescent retry keeps the latched uncertain lower close
    # attached with the reservation released.
    fx = search_owner_world
    world = _world(tmp_path, monkeypatch, fx, "cfg-custody-uncertain")
    inst = None
    try:
        custody = stores.SearchStoreCustody()
        created_pairs = []
        real_acquire = stores.ExistingStorePair.acquire

        def record_acquire(self, original_root, derived_root):
            created_pairs.append(self)
            return real_acquire(self, original_root, derived_root)

        monkeypatch.setattr(stores.ExistingStorePair, "acquire",
                            record_acquire)
        inst = _instrument(monkeypatch, world, fx, custody,
                           [_search_request_body()],
                           trace_closes=False)
        real_open = stores._DerivedStore._open_existing

        def uncertain_open(cls, root, *, end):
            store = real_open(root, end=end)
            owner = store._owner
            real_cleanup = owner.cleanup

            def cleanup():
                error = real_cleanup()
                owner.unknown.add(999999)
                return error

            owner.cleanup = cleanup
            return store

        monkeypatch.setattr(stores._DerivedStore, "_open_existing",
                            classmethod(uncertain_open))
        outcome = entry_fixture._entry(
            world["config_path"], inst["stop"], **inst["deps"])
        assert type(outcome) is proc.PrivateServingProcessOutcome
        assert (outcome.kind, outcome.reason) == (proc.KIND_STOPPED, None)
        head, body = _read_wire(inst["peers"][0])
        request_id = json.loads(body)["request_id"]
        expected_head, expected_doc = _refusal_wire(
            500, "route-internal", "internal route failure", request_id)
        assert body == expected_doc and head == expected_head
        assert len(created_pairs) == 1
        attached = created_pairs[0]
        assert custody.pair is attached
        assert attached.original._closed is True
        assert attached.original._owner.fds == set()
        assert attached.derived._closed is True
        assert attached.derived._pending is True
        assert attached.derived._owner.fds == set()
        assert attached.derived._owner.unknown == {999999}
        assert inst["slots"]._active == 0
        with pytest.raises(stores.StorePairError):
            custody.retry_release()
        assert custody.pair is attached
        assert attached.derived._closed is True
        assert attached.derived._pending is True
    finally:
        if inst is not None:
            _closed_peers(inst["peers"])
        world["client"].close()
        world["transport"].close()
