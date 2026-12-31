"""Synthetic operation-scoped stores through the existing guarded search."""

from dataclasses import replace
import json
import os
import time
from types import SimpleNamespace

import pytest

import test_private_online_serving_search as serving
from test_private_online_search_owner import (
    _assert_public_oracle,
    search_owner_world,  # noqa: F401
    short_titled_product,  # noqa: F401
)
from test_rerank_local_transport import ControlledCollaborator
from test_rerank_normal_composition import LIMIT, MODEL_FP, OWNER, UID, _profile_inputs
from test_rerank_pair_request import expected_fingerprint, native_fixture

from slaif_raggedized_helper import (
    config,
    private_online_query_request as query_request,
    private_online_serving_policy_observation as startup_policy,
    private_online_serving_stores as stores,
    rerank_local_transport as rlt,
    source_evidence as evidence,
)

pss = serving.pss
psl = serving.psl
psrt = serving.psrt
prw = serving.prw
query = serving.query
REQUEST_ID = serving.REQUEST_ID
OriginalStore = stores._OriginalStore
DerivedStore = stores._DerivedStore


def _approved_roots(fx):
    return str(fx["d"]["store_root"]), str(fx["d"]["derived_root"])


def _connected(fx, handoff, end, pool, *, composition=None, ready=True,
               snapshot_observation=None, request_id=REQUEST_ID, **resources):
    selected, snapshot, gateway, profile, fallback = serving._ready_connected_facts(
        fx["final1"], 1)
    if snapshot_observation is not None:
        snapshot = snapshot_observation
    data = fx["d"]
    return pss._execute_connected_serving_search_operation(
        handoff, request_id, end=end, slots=pool, store_root=str(fx["root"]),
        encoder=fx["encoder"], composition=composition,
        expected_snapshot_id=fx["final1"], expected_generation=1,
        owners=serving._owners(data), grants=serving.GRANTS_OK,
        restrictions=None, template_id=serving.TEMPLATE_ID,
        policy=serving.POLICY, policy_observation=lambda: serving.POLICY,
        default_result_count=4, max_result_count=serving.MAX_RESULT_COUNT,
        byte_ceiling=serving.BYTE_CEILING, selection=selected,
        snapshot=snapshot if ready else None, gateway=gateway,
        profile=profile, fallback=fallback, **resources)


def _observe_opens(monkeypatch, calls, *, observe=None):
    original_open = OriginalStore._open_existing
    derived_open = DerivedStore._open_existing

    def record(phase, root, end):
        calls.append((phase, root, end))
        if observe is not None:
            observe(phase)

    def open_original(cls, root, *, end):
        record("open-original", root, end)
        return original_open(root, end=end)

    def open_derived(cls, root, *, end):
        record("open-derived", root, end)
        return derived_open(root, end=end)

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(open_original))
    monkeypatch.setattr(DerivedStore, "_open_existing", classmethod(open_derived))


def _fixed_refusal(status=500):
    if status == 504:
        return prw.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded", REQUEST_ID, None)
    return prw.RouteRefusalWire(
        500, "route-internal", "internal route failure", REQUEST_ID, None)


def _staged_empty(fx):
    result = serving.sor.SearchResponse(
        serving.sor.KIND_RESPONSE, REQUEST_ID, fx["final1"], "success",
        serving.sor.MODE_EMPTY, False, None, None, None, ())
    staged = serving.psw.stage_search_response_wire(result, serving.BYTE_CEILING)
    assert type(staged) is serving.psw.SearchWireStaged
    return psrt.OnlineSearchRouteResult(REQUEST_ID, psrt.STATUS_SUCCESS, staged.payload)


def test_connected_owned_pair_releases_real_search_after_both_closes(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    fx = search_owner_world
    original_root, derived_root = _approved_roots(fx)
    with monkeypatch.context() as startup_patch:
        _, _, reader, startup_counts = serving._policy(
            tmp_path, startup_patch, fx, "owned-search-startup")
        encoder_checks = []
        real_encoder_check = fx["encoder"]._check_startup_identity

        def check_encoder(end, expected):
            encoder_checks.append(end)
            return real_encoder_check(end, expected)

        startup_patch.setattr(fx["encoder"], "_check_startup_identity", check_encoder)
        startup_end = time.monotonic() + 25.0
        startup = stores.ExistingStorePair(startup_end)
        try:
            assert startup.acquire(original_root, derived_root) is startup
            observed = startup_policy.observe_startup_snapshot_policy(
                reader, fx["final1"], 1, startup.original, startup.derived,
                str(fx["root"]), fx["encoder"], owners=serving._owners(fx["d"]),
                grants=serving.GRANTS_OK, restrictions=None,
                template_id=serving.TEMPLATE_ID, policy=serving.POLICY,
                policy_observation=lambda: serving.POLICY, end=startup_end)
            assert type(observed) is serving.psst.SnapshotObservation
            assert observed.snapshot_id == fx["final1"]
            assert observed.policy_epoch == 1 and observed.ready is True
            assert startup_counts["capture"] == startup_counts["read_selection"] == 1
            assert len(encoder_checks) == 1 and encoder_checks[0] is startup_end
            assert startup.original._end is startup.derived._end is startup_end
        finally:
            startup.release()
    assert startup.original._closed and startup.derived._closed

    runtime, definition = native_fixture(tmp_path)
    fingerprint = "sha256:" + expected_fingerprint(definition)
    private = tmp_path / "private"
    private.mkdir(mode=0o700)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = rlt.RerankLocalTransport(
        private, UID, collaborator, model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=fingerprint, clock=time.monotonic)
    transport.open()
    holder["transport"] = transport
    client = rlt.RerankLocalClient(
        private, expected_model_fingerprint=MODEL_FP,
        expected_tokenizer_fingerprint=fingerprint, deadline_seconds=15.0)
    try:
        assert transport.warm() is True
        config, manifest, worker, scope, facts = _profile_inputs(fingerprint)
        prepared = query._prepare_retained_rerank_runtime(
            client, config, manifest, worker, end=time.monotonic() + 25.0,
            expected_epoch=worker.epoch, gate_evidence=facts,
            serving_scope=scope, definition=definition, runtime=runtime, limit=LIMIT)

        pool = psl.ServingOperationSlots(total=1, per_principal=1)
        trace, rechecks, excerpts, staged = [], [], [], []
        real_gate = serving.psst.project_readiness
        real_bind = query._bind_retained_rerank_composition
        real_pin = serving.pin.PinOwner._acquire_admitted_online_route
        real_pin_close = serving.pin.PinOwner.close
        real_query = query_request._execute_admitted_online_query_route
        real_expose = evidence.expose_retained_original_excerpt
        real_dispatch = client.rerank
        real_stage = serving.psw.stage_search_response_wire
        real_recheck = serving.ppr.PolicyRequestAdmission.recheck
        real_original_close = OriginalStore.close
        real_derived_close = DerivedStore.close
        real_slot_release = psl.ServingOperationSlot.release

        def gate(*args, **kwargs):
            assert kwargs["snapshot"] is observed
            trace.append(("readiness", pool._active))
            return real_gate(*args, **kwargs)

        def bind(value, request_id, operation_end):
            assert value is prepared and request_id == REQUEST_ID
            assert operation_end is end
            assert not collaborator.starts
            trace.append(("bind", pool._active))
            return real_bind(value, request_id, operation_end)

        def check_handles(original, derived, root):
            assert original is pair.original and derived is pair.derived
            assert original is not startup.original and derived is not startup.derived
            assert original is not fx["d"]["store"] and derived is not fx["d"]["derived"]
            assert original._end is derived._end is end
            assert not original._closed and not derived._closed
            assert root == str(fx["root"])
            assert pool._active == 1

        def acquire_pin(owner, admission, original, derived, root, **kwargs):
            assert admission is handoff.route_admission
            assert kwargs["expected_snapshot_id"] == observed.snapshot_id
            assert kwargs["expected_generation"] == 1
            check_handles(original, derived, root)
            trace.append(("pin", pool._active))
            return real_pin(owner, admission, original, derived, root, **kwargs)

        def run_query(admission, owner, original, derived, root, encoder, **kwargs):
            assert admission is handoff.route_admission
            assert kwargs["composition"].request_id == REQUEST_ID
            assert kwargs["composition"].client is client
            check_handles(original, derived, root)
            trace.append(("query", pool._active))
            return real_query(admission, owner, original, derived, root, encoder, **kwargs)

        def expose(original, derived, root, *args, **kwargs):
            check_handles(original, derived, root)
            assert kwargs["end"] is end
            excerpts.append(1)
            return real_expose(original, derived, root, *args, **kwargs)

        def dispatch(request, operation_end):
            assert request.request_id == REQUEST_ID and operation_end is end
            trace.append(("worker", pool._active))
            return real_dispatch(request, operation_end)

        def close_pin(owner):
            trace.append(("pin-close", pool._active))
            return real_pin_close(owner)

        def stage(response, byte_ceiling):
            trace.append(("stage", pool._active))
            out = real_stage(response, byte_ceiling)
            staged.append(out)
            return out

        def recheck(record, *, deadline_ms):
            rechecks.append((record, pool._active, bool(staged)))
            return real_recheck(record, deadline_ms=deadline_ms)

        def close_original(original):
            if original is pair.original:
                trace.append(("original-close", pool._active))
                assert pair.derived._closed
            return real_original_close(original)

        def close_derived(derived):
            if derived is pair.derived:
                trace.append(("derived-close", pool._active))
                assert not pair.original._closed
            return real_derived_close(derived)

        def release_slot(slot):
            trace.append(("release", pool._active))
            assert pair.original._closed and pair.derived._closed
            return real_slot_release(slot)

        def monotonic():
            if trace and trace[-1][0] == "release":
                trace.append(("final-cutoff", pool._active))
            return time.monotonic()

        monkeypatch.setattr(serving.psst, "project_readiness", gate)
        monkeypatch.setattr(query, "_bind_retained_rerank_composition", bind)
        monkeypatch.setattr(serving.pin.PinOwner, "_acquire_admitted_online_route", acquire_pin)
        monkeypatch.setattr(query_request, "_execute_admitted_online_query_route", run_query)
        monkeypatch.setattr(evidence, "expose_retained_original_excerpt", expose)
        monkeypatch.setattr(client, "rerank", dispatch)
        monkeypatch.setattr(serving.pin.PinOwner, "close", close_pin)
        monkeypatch.setattr(serving.psw, "stage_search_response_wire", stage)
        monkeypatch.setattr(serving.ppr.PolicyRequestAdmission, "recheck", recheck)
        monkeypatch.setattr(OriginalStore, "close", close_original)
        monkeypatch.setattr(DerivedStore, "close", close_derived)
        monkeypatch.setattr(psl.ServingOperationSlot, "release", release_slot)
        monkeypatch.setattr(pss, "time", SimpleNamespace(monotonic=monotonic))

        opens = []
        _observe_opens(
            monkeypatch, opens, observe=lambda phase: trace.append((phase, pool._active)))
        end = time.monotonic() + 30.0
        assert end > startup_end
        pair = stores.ExistingStorePair(end)
        handoff, _, counts, owner, peer, _, _ = serving._input_owner_search(
            tmp_path, monkeypatch, fx, "owned-search", end=end)
        try:
            assert type(handoff) is serving.sio.ServingInputHandoff
            result = _connected(
                fx, handoff, end, pool, composition=prepared, store_pair=pair,
                original_root=original_root, derived_root=derived_root,
                snapshot_observation=observed)
        finally:
            owner.close()
            peer.close()

        assert type(result) is psrt.OnlineSearchRouteResult
        assert result.request_id == REQUEST_ID and result.status == psrt.STATUS_SUCCESS
        assert len(staged) == 1 and result.payload is staged[0].payload
        assert opens == [("open-original", original_root, end), ("open-derived", derived_root, end)]
        assert all(seen_end is end for _, _, seen_end in opens)
        assert trace == [
            ("readiness", 0), ("bind", 1), ("open-original", 1), ("open-derived", 1),
            ("pin", 1), ("query", 1), ("worker", 1),
            ("pin-close", 1), ("stage", 1), ("derived-close", 1), ("original-close", 1),
            ("release", 1), ("final-cutoff", 0),
        ]
        document = json.loads(result.payload)
        assert document["snapshot_id"] == observed.snapshot_id
        assert document["retrieval_mode"] == serving.sor.MODE_RERANKED
        assert document["status"] == "success"
        assert [(hit["document_id"], hit["rerank_score"]) for hit in document["hits"]] == [
            ("a", 0.5), ("c", 0.25),
        ]
        for hit in document["hits"]:
            _assert_public_oracle(
                fx["d"], fx["source"], serving._hit_from_json(hit), hit["document_id"])
        assert len(excerpts) == sum(len(hit["source_spans"]) for hit in document["hits"])
        record = handoff.route_admission.operation.admission
        assert record._end is end
        assert all(seen is record for seen, _, _ in rechecks)
        assert len(rechecks) == serving.RECHECKS_OPERATION_FULL
        assert rechecks[0][1:] == (0, False)
        assert all(item[1:] == (1, False) for item in rechecks[1:-1])
        assert rechecks[-1][1:] == (1, True)
        assert counts["capture"] == counts["admit"] == counts["match"] == 1
        assert len(collaborator.starts) == 1
        assert collaborator.starts[0].wire.request_id == REQUEST_ID
        assert set(transport.results(OWNER)) == {REQUEST_ID}
        assert transport.live_operations() == ()
        assert pool._active == 0 and pool._live == set() and pool._principals == {}
        assert pair.original._owner.fds == pair.derived._owner.fds == set()
    finally:
        client.close()
        transport.close()


def test_connected_borrowed_handles_keep_caller_ownership(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    fx = search_owner_world
    original = fx["d"]["store"]
    derived = fx["d"]["derived"]
    original_identity = os.fstat(original._fd).st_ino
    outcome = _staged_empty(fx)
    end = time.monotonic() + 30.0
    handoff, _, _, owner, peer = serving._handoff_search(
        tmp_path, monkeypatch, fx, "borrowed-search", end=end)
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    routes = []

    def unexpected_store_work(*args, **kwargs):
        pytest.fail("the borrowed operation reached store ownership work")

    def search(admission, request_id, **kwargs):
        assert admission is handoff.route_admission and request_id == REQUEST_ID
        assert kwargs["originals"] is original and kwargs["derived"] is derived
        assert kwargs["end"] is end and pool._active == 1
        routes.append(admission)
        return outcome

    try:
        with monkeypatch.context() as scoped:
            scoped.setattr(stores.ExistingStorePair, "acquire", unexpected_store_work)
            scoped.setattr(stores.ExistingStorePair, "release", unexpected_store_work)
            scoped.setattr(OriginalStore, "_open_existing", unexpected_store_work)
            scoped.setattr(DerivedStore, "_open_existing", unexpected_store_work)
            scoped.setattr(OriginalStore, "close", unexpected_store_work)
            scoped.setattr(DerivedStore, "close", unexpected_store_work)
            scoped.setattr(psrt, "_execute_admitted_online_search_route_admitted", search)
            assert _connected(
                fx, handoff, end, pool, originals=original, derived=derived) is outcome
        assert routes == [handoff.route_admission]
        assert os.fstat(original._fd).st_ino == original_identity
        assert not derived._closed
        assert pool._active == 0 and pool._live == set()
    finally:
        owner.close()
        peer.close()


@pytest.mark.parametrize("control", [
    "mixed", "missing-pair", "foreign-pair", "relative-derived-root",
    "rejected-handoff", "different-end", "equal-copy-end", "claimed-pair",
    "unready", "occupied", "remaining-window",
])
def test_owned_store_input_controls_reach_zero_typed_opens(
        search_owner_world, tmp_path, monkeypatch, control):  # noqa: F811
    fx = search_owner_world
    original_root, derived_root = _approved_roots(fx)
    admitted_end = time.monotonic() + 30.0
    end = admitted_end + 30.0 if control == "remaining-window" else admitted_end
    handoff, _, _, owner, peer = serving._handoff_search(
        tmp_path, monkeypatch, fx, "owned-search-input", end=admitted_end)
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    pair_end = end
    if control == "different-end":
        pair_end = end + 0.25
    elif control == "equal-copy-end":
        pair_end = float.fromhex(end.hex())
        assert pair_end == end and pair_end is not end
    pair = stores.ExistingStorePair(pair_end)
    kwargs = dict(store_pair=pair, original_root=original_root, derived_root=derived_root)
    occupied = None
    prepared = None
    try:
        if control == "mixed":
            kwargs["originals"] = fx["d"]["store"]
        elif control == "missing-pair":
            kwargs["store_pair"] = None
        elif control == "foreign-pair":
            kwargs["store_pair"] = object()
        elif control == "relative-derived-root":
            kwargs["derived_root"] = "relative"
        elif control == "rejected-handoff":
            handoff = replace(handoff, end=end + 0.5)
        elif control == "claimed-pair":
            pair._claimed = True
        elif control == "occupied":
            occupied = psl.admit_serving_operation(handoff.route_admission, pool)
            assert type(occupied) is psl.ServingOperationSlot
        elif control == "remaining-window":
            # The synthetic over-ceiling handoff reaches the search
            # owner's own admission boundary with one unchanged end.
            admission = replace(handoff.route_admission, end=end)
            object.__setattr__(admission.operation.admission, "_end", end)
            handoff = replace(handoff, end=end, route_admission=admission)
        if control in ("unready", "occupied"):
            prepared = object.__new__(query.RetainedRerankRuntime)

        def unexpected(*args, **kwargs):
            pytest.fail("the bounded input control reached later work")

        opens = []
        _observe_opens(monkeypatch, opens)
        monkeypatch.setattr(query, "_bind_retained_rerank_composition", unexpected)
        monkeypatch.setattr(psrt, "_execute_admitted_online_search_route_admitted", unexpected)
        outcome = _connected(
            fx, handoff, end, pool, composition=prepared, ready=control != "unready", **kwargs)
        if control == "unready":
            assert outcome == prw.make_profile_unavailable_refusal(REQUEST_ID)
        elif control == "occupied":
            assert outcome == prw.RouteRefusalWire(
                429, "capacity-exhausted", "capacity unavailable", REQUEST_ID, None)
        else:
            assert outcome == _fixed_refusal()
        assert opens == []
        assert pair.original is pair.derived is None
        assert pair.end is pair_end
        assert pair._claimed is (control == "claimed-pair")
        if control == "remaining-window":
            assert handoff.end is handoff.route_admission.end is end
            assert handoff.route_admission.operation.admission._end is end
        assert pool._active == int(occupied is not None)
        assert pool._live == ({occupied} if occupied is not None else set())
    finally:
        owner.close()
        peer.close()
        if occupied is not None:
            occupied.release()


@pytest.mark.parametrize("control", [
    "second-open", "post-open-drift", "pending-close",
    "interrupted-close", "interrupted-route", "cleanup-cutoff",
])
def test_owned_pair_failure_keeps_independent_cleanup(
        search_owner_world, tmp_path, monkeypatch, control):  # noqa: F811
    fx = search_owner_world
    original_root, derived_root = _approved_roots(fx)
    if control == "second-open":
        no_layout = tmp_path / "empty-derived"
        no_layout.mkdir(mode=0o700)
        derived_root = str(no_layout)
    staged = _staged_empty(fx)
    end = time.monotonic() + 30.0
    handoff, _, _, owner, peer = serving._handoff_search(
        tmp_path, monkeypatch, fx, "owned-search-cleanup", end=end)
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    pair = stores.ExistingStorePair(end)
    opens, closes, reads_after_crossing = [], [], []
    route_stop = KeyboardInterrupt("synthetic route interruption")
    close_stop = KeyboardInterrupt("synthetic close interruption")
    locked_store = None
    crossed = False
    record = handoff.route_admission.operation.admission
    try:
        with monkeypatch.context() as scoped:
            _observe_opens(scoped, opens)
            real_derived_open = DerivedStore._open_existing
            real_derived_close = DerivedStore.close
            real_original_close = OriginalStore.close
            real_slot_release = psl.ServingOperationSlot.release

            def observe_derived(cls, root, *, end):
                resource = real_derived_open(root, end=end)
                if control == "post-open-drift":
                    object.__setattr__(record, "_invalid", True)
                return resource

            def admit_search(admission, request_id, **kwargs):
                assert control not in ("second-open", "post-open-drift")
                assert admission is handoff.route_admission
                assert kwargs["originals"] is pair.original and kwargs["derived"] is pair.derived
                assert kwargs["end"] is end and request_id == REQUEST_ID
                assert pool._active == 1
                closes.append("route")
                if control == "interrupted-route":
                    raise route_stop
                return staged

            def close_derived(derived):
                nonlocal locked_store
                assert derived is pair.derived and pool._active == 1
                closes.append("derived")
                if control in ("interrupted-close", "interrupted-route"):
                    raise close_stop
                if control == "pending-close":
                    assert derived._read_guard.acquire(blocking=False)
                    locked_store = derived
                return real_derived_close(derived)

            def close_original(original):
                nonlocal crossed, locked_store
                assert original is pair.original and pool._active == 1
                closes.append("original")
                if control == "second-open":
                    assert original._read_guard.acquire(blocking=False)
                    locked_store = original
                real_original_close(original)
                if control == "cleanup-cutoff":
                    crossed = True

            def release_slot(slot):
                assert pool._active == 1
                closes.append("slot")
                return real_slot_release(slot)

            def monotonic():
                if crossed:
                    reads_after_crossing.append(pool._active)
                    return end
                return time.monotonic()

            scoped.setattr(DerivedStore, "_open_existing", classmethod(observe_derived))
            scoped.setattr(DerivedStore, "close", close_derived)
            scoped.setattr(OriginalStore, "close", close_original)
            scoped.setattr(psl.ServingOperationSlot, "release", release_slot)
            scoped.setattr(psrt, "_execute_admitted_online_search_route_admitted", admit_search)
            scoped.setattr(pss, "time", SimpleNamespace(monotonic=monotonic))

            if control in ("interrupted-close", "interrupted-route"):
                with pytest.raises(KeyboardInterrupt) as caught:
                    _connected(fx, handoff, end, pool, store_pair=pair,
                               original_root=original_root, derived_root=derived_root)
                expected_stop = route_stop if control == "interrupted-route" else close_stop
                assert caught.value is expected_stop
                frames = serving._module_frames(caught.value)
                assert frames
                for frame in frames:
                    for name in ("handoff", "store_pair", "original_root", "derived_root",
                                 "originals", "derived", "result"):
                        assert frame.f_locals[name] is None
            else:
                result = _connected(fx, handoff, end, pool, store_pair=pair,
                                    original_root=original_root, derived_root=derived_root)
                assert result == _fixed_refusal(504 if control == "cleanup-cutoff" else 500)

        assert opens == [
            ("open-original", original_root, end), ("open-derived", derived_root, end),
        ]
        assert all(seen_end is end for _, _, seen_end in opens)
        assert pair.end is end and record._end is end
        assert pool._active == 0 and pool._live == set() and pool._principals == {}
        if control == "second-open":
            assert closes == ["original", "slot"]
            assert pair.derived is None and pair.original is locked_store
            assert not pair.original._closed and len(pair.original._owner.fds) == 3
        else:
            assert closes == (["derived", "original", "slot"] if control == "post-open-drift"
                              else ["route", "derived", "original", "slot"])
            assert pair.original._closed and pair.original._owner.fds == set()
            pending = control in ("pending-close", "interrupted-close", "interrupted-route")
            assert pair.derived._closed is not pending
            assert len(pair.derived._owner.fds) == (5 if pending else 0)
        if control == "cleanup-cutoff":
            assert reads_after_crossing == [0]
    finally:
        owner.close()
        peer.close()
        if locked_store is not None:
            locked_store._read_guard.release()
        pair.release()
    assert pair.original._closed and pair.original._owner.fds == set()
    if pair.derived is not None:
        assert pair.derived._closed and pair.derived._owner.fds == set()


def _custody_world(tmp_path, monkeypatch, fx, name):
    # The genuine synthetic retained-evidence world of the custody
    # witnesses: the startup observation lease under its own earlier
    # end, the exact native definition and the warmed synthetic
    # reranker with its prepared retained runtime.
    original_root, derived_root = _approved_roots(fx)
    with monkeypatch.context() as startup_patch:
        _, _, reader, startup_counts = serving._policy(
            tmp_path, startup_patch, fx, name + "-startup")
        startup_end = time.monotonic() + 25.0
        startup = stores.ExistingStorePair(startup_end)
        try:
            assert startup.acquire(original_root, derived_root) is startup
            observed = startup_policy.observe_startup_snapshot_policy(
                reader, fx["final1"], 1, startup.original, startup.derived,
                str(fx["root"]), fx["encoder"], owners=serving._owners(fx["d"]),
                grants=serving.GRANTS_OK, restrictions=None,
                template_id=serving.TEMPLATE_ID, policy=serving.POLICY,
                policy_observation=lambda: serving.POLICY, end=startup_end)
        finally:
            startup.release()
        assert startup_counts["capture"] == startup_counts["read_selection"] == 1
    assert startup.original._closed and startup.derived._closed
    assert type(observed) is serving.psst.SnapshotObservation
    assert observed.snapshot_id == fx["final1"]
    assert observed.policy_epoch == 1 and observed.ready is True

    runtime, definition = native_fixture(tmp_path)
    fingerprint = "sha256:" + expected_fingerprint(definition)
    private = tmp_path / "private"
    private.mkdir(mode=0o700)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = rlt.RerankLocalTransport(
        private, UID, collaborator, model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=fingerprint, clock=time.monotonic)
    transport.open()
    holder["transport"] = transport
    client = rlt.RerankLocalClient(
        private, expected_model_fingerprint=MODEL_FP,
        expected_tokenizer_fingerprint=fingerprint, deadline_seconds=15.0)
    assert transport.warm() is True
    config_input, manifest, worker, scope, facts = _profile_inputs(fingerprint)
    prepared = query._prepare_retained_rerank_runtime(
        client, config_input, manifest, worker, end=time.monotonic() + 25.0,
        expected_epoch=worker.epoch, gate_evidence=facts,
        serving_scope=scope, definition=definition, runtime=runtime, limit=LIMIT)
    return (original_root, derived_root, observed, runtime, definition,
            collaborator, transport, client, prepared)


def test_connected_custody_releases_real_search_and_detaches_a_clean_pair(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    fx = search_owner_world
    (original_root, derived_root, observed, runtime, definition,
     collaborator, transport, client, prepared) = _custody_world(
        tmp_path, monkeypatch, fx, "custody-positive")
    try:
        pool = psl.ServingOperationSlots(total=1, per_principal=1)
        trace, opens, binds, dispatch_ends, staged, rechecks, excerpts = (
            [], [], [], [], [], [], [])
        real_gate = serving.psst.project_readiness
        real_bind = query._bind_retained_rerank_composition
        real_pin = serving.pin.PinOwner._acquire_admitted_online_route
        real_pin_close = serving.pin.PinOwner.close
        real_query = query_request._execute_admitted_online_query_route
        real_expose = evidence.expose_retained_original_excerpt
        real_dispatch = client.rerank
        real_stage = serving.psw.stage_search_response_wire
        real_recheck = serving.ppr.PolicyRequestAdmission.recheck
        real_original_close = OriginalStore.close
        real_derived_close = DerivedStore.close
        real_slot_release = psl.ServingOperationSlot.release

        created_pairs = []
        expected_admissions = []
        real_acquire = stores.ExistingStorePair.acquire

        def acquire_pair(self, original_root, derived_root):
            created_pairs.append(self)
            return real_acquire(self, original_root, derived_root)

        def gate(*args, **kwargs):
            assert kwargs["snapshot"] is observed
            trace.append(("readiness", pool._active))
            return real_gate(*args, **kwargs)

        def bind(value, request_id, operation_end):
            assert value is prepared
            assert request_id in (REQUEST_ID, request_id2)
            binds.append(operation_end)
            trace.append(("bind", pool._active))
            return real_bind(value, request_id, operation_end)

        def check_handles(original, derived, root):
            pair = created_pairs[-1]
            assert original is pair.original and derived is pair.derived
            assert original._end is derived._end is pair.end
            assert not original._closed and not derived._closed
            assert root == str(fx["root"])
            assert pool._active == 1

        def acquire_pin(owner, admission, original, derived, root, **kwargs):
            assert admission in expected_admissions
            assert kwargs["expected_snapshot_id"] == observed.snapshot_id
            assert kwargs["expected_generation"] == 1
            check_handles(original, derived, root)
            trace.append(("pin", pool._active))
            return real_pin(owner, admission, original, derived, root, **kwargs)

        def run_query(admission, owner, original, derived, root, encoder, **kwargs):
            assert admission in expected_admissions
            assert kwargs["composition"].request_id in (REQUEST_ID, request_id2)
            check_handles(original, derived, root)
            trace.append(("query", pool._active))
            return real_query(admission, owner, original, derived, root, encoder,
                              **kwargs)

        def expose(original, derived, root, *args, **kwargs):
            check_handles(original, derived, root)
            assert kwargs["end"] is created_pairs[-1].end
            excerpts.append(1)
            return real_expose(original, derived, root, *args, **kwargs)

        def dispatch(request, operation_end):
            assert request.request_id in (REQUEST_ID, request_id2)
            dispatch_ends.append(operation_end)
            trace.append(("worker", pool._active))
            return real_dispatch(request, operation_end)

        def close_pin(owner):
            trace.append(("pin-close", pool._active))
            return real_pin_close(owner)

        def stage(response, byte_ceiling):
            trace.append(("stage", pool._active))
            out = real_stage(response, byte_ceiling)
            staged.append(out)
            return out

        def recheck(record, *, deadline_ms):
            rechecks.append((record, pool._active, bool(staged)))
            return real_recheck(record, deadline_ms=deadline_ms)

        def close_original(original):
            pair = created_pairs[-1]
            if original is pair.original:
                trace.append(("original-close", pool._active))
                assert pair.derived._closed
            return real_original_close(original)

        def close_derived(derived):
            pair = created_pairs[-1]
            if derived is pair.derived:
                trace.append(("derived-close", pool._active))
                assert not pair.original._closed
            return real_derived_close(derived)

        def release_slot(slot):
            trace.append(("release", pool._active))
            pair = created_pairs[-1]
            assert pair.original._closed and pair.derived._closed
            return real_slot_release(slot)

        def monotonic():
            if trace and trace[-1][0] == "release":
                trace.append(("final-cutoff", pool._active))
            return time.monotonic()

        monkeypatch.setattr(serving.psst, "project_readiness", gate)
        monkeypatch.setattr(query, "_bind_retained_rerank_composition", bind)
        monkeypatch.setattr(serving.pin.PinOwner, "_acquire_admitted_online_route",
                            acquire_pin)
        monkeypatch.setattr(query_request, "_execute_admitted_online_query_route",
                            run_query)
        monkeypatch.setattr(evidence, "expose_retained_original_excerpt", expose)
        monkeypatch.setattr(client, "rerank", dispatch)
        monkeypatch.setattr(serving.pin.PinOwner, "close", close_pin)
        monkeypatch.setattr(serving.psw, "stage_search_response_wire", stage)
        monkeypatch.setattr(serving.ppr.PolicyRequestAdmission, "recheck", recheck)
        monkeypatch.setattr(stores.ExistingStorePair, "acquire", acquire_pair)
        monkeypatch.setattr(OriginalStore, "close", close_original)
        monkeypatch.setattr(DerivedStore, "close", close_derived)
        monkeypatch.setattr(psl.ServingOperationSlot, "release", release_slot)
        monkeypatch.setattr(pss, "time", SimpleNamespace(monotonic=monotonic))
        _observe_opens(monkeypatch, opens,
                       observe=lambda phase: trace.append((phase, pool._active)))

        end = time.monotonic() + 30.0
        request_id2 = REQUEST_ID + "-custody-2"
        custody = stores.SearchStoreCustody()
        roots = config.ServingStoreRootsConfig(
            originals=original_root, derived=derived_root,
            snapshots=str(fx["root"]))
        handoff, _, counts, owner, peer, _body, _trailing = serving._input_owner_search(
            tmp_path, monkeypatch, fx, "custody-positive", end=end)
        expected_admissions.append(handoff.route_admission)
        record = handoff.route_admission.operation.admission
        try:
            assert type(handoff) is serving.sio.ServingInputHandoff
            result = _connected(
                fx, handoff, end, pool, composition=prepared,
                store_custody=custody, store_roots=roots,
                snapshot_observation=observed)
        finally:
            owner.close()
            peer.close()

        # One fresh pair under the exact captured operation end, built by
        # the leaf and attached to the custodian before the typed opens.
        assert len(created_pairs) == 1
        attached = created_pairs[0]
        assert attached.end is end
        assert custody.pair is None
        assert type(result) is psrt.OnlineSearchRouteResult
        assert result.request_id == REQUEST_ID and result.status == psrt.STATUS_SUCCESS
        assert len(staged) == 1 and result.payload is staged[0].payload
        assert opens[:2] == [
            ("open-original", original_root, end),
            ("open-derived", derived_root, end)]
        assert binds == [end] and dispatch_ends == [end]
        full_trace = [
            ("readiness", 0), ("bind", 1), ("open-original", 1),
            ("open-derived", 1), ("pin", 1), ("query", 1), ("worker", 1),
            ("pin-close", 1), ("stage", 1), ("derived-close", 1),
            ("original-close", 1), ("release", 1), ("final-cutoff", 0)]
        assert trace == full_trace
        document = json.loads(result.payload)
        assert document["snapshot_id"] == observed.snapshot_id
        assert document["retrieval_mode"] == serving.sor.MODE_RERANKED
        assert document["status"] == "success"
        assert [(hit["document_id"], hit["rerank_score"])
                for hit in document["hits"]] == [("a", 0.5), ("c", 0.25)]
        for hit in document["hits"]:
            _assert_public_oracle(
                fx["d"], fx["source"], serving._hit_from_json(hit), hit["document_id"])
        assert len(excerpts) == sum(len(hit["source_spans"])
                                    for hit in document["hits"])
        assert record._end is end
        assert all(seen is record for seen, _, _ in rechecks)
        assert len(rechecks) == serving.RECHECKS_OPERATION_FULL
        assert rechecks[0][1:] == (0, False)
        assert all(item[1:] == (1, False) for item in rechecks[1:-1])
        assert rechecks[-1][1:] == (1, True)
        assert counts["capture"] == counts["admit"] == counts["match"] == 1
        assert len(collaborator.starts) == 1
        assert collaborator.starts[0].wire.request_id == REQUEST_ID
        assert set(transport.results(OWNER)) == {REQUEST_ID}
        assert transport.live_operations() == ()
        assert pool._active == 0 and pool._live == set() and pool._principals == {}
        assert attached.original._owner.fds == attached.derived._owner.fds == set()

        # A second accepted call on the same custodian witnesses a
        # fresh pair under its own distinct operation end and
        # request identity; the retained runtime is re-bound per
        # request through the existing per-request binding.
        end2 = time.monotonic() + 30.0
        assert end2 > end
        handoff2, _, counts2, owner2, peer2 = serving._handoff_search(
            tmp_path, monkeypatch, fx, "custody-positive-second", end=end2,
            request_id=request_id2)
        expected_admissions.append(handoff2.route_admission)
        record2 = handoff2.route_admission.operation.admission
        try:
            result2 = _connected(
                fx, handoff2, end2, pool, composition=prepared,
                store_custody=custody, store_roots=roots,
                snapshot_observation=observed, request_id=request_id2)
        finally:
            owner2.close()
            peer2.close()
        assert len(created_pairs) == 2
        attached2 = created_pairs[1]
        assert attached2 is not attached
        assert attached2.end is end2 and attached2.end is not end
        assert custody.pair is None
        assert type(result2) is psrt.OnlineSearchRouteResult
        assert result2.request_id == request_id2
        assert result2.status == psrt.STATUS_SUCCESS
        assert len(staged) == 2 and result2.payload is staged[1].payload
        assert opens[2:] == [
            ("open-original", original_root, end2),
            ("open-derived", derived_root, end2)]
        assert binds == [end, end2] and dispatch_ends == [end, end2]
        assert trace == full_trace * 2
        document2 = json.loads(result2.payload)
        assert document2["request_id"] == request_id2
        assert document2["snapshot_id"] == observed.snapshot_id
        assert document2["retrieval_mode"] == serving.sor.MODE_RERANKED
        assert [(hit["document_id"], hit["rerank_score"])
                for hit in document2["hits"]] == [("a", 0.5), ("c", 0.25)]
        for hit in document2["hits"]:
            _assert_public_oracle(
                fx["d"], fx["source"], serving._hit_from_json(hit), hit["document_id"])
        assert len(excerpts) == 2 * sum(len(hit["source_spans"])
                                        for hit in document["hits"])
        assert record2._end is end2
        assert all(seen is record for seen, _, _
                   in rechecks[:serving.RECHECKS_OPERATION_FULL])
        assert all(seen is record2 for seen, _, _
                   in rechecks[serving.RECHECKS_OPERATION_FULL:])
        assert len(rechecks) == 2 * serving.RECHECKS_OPERATION_FULL
        assert counts2["capture"] == counts2["admit"] == counts2["match"] == 1
        assert len(collaborator.starts) == 2
        assert collaborator.starts[1].wire.request_id == request_id2
        assert set(transport.results(OWNER)) == {REQUEST_ID, request_id2}
        assert transport.live_operations() == ()
        assert pool._active == 0 and pool._live == set() and pool._principals == {}
        assert attached2.original._owner.fds == attached2.derived._owner.fds == set()
    finally:
        client.close()
        transport.close()


def test_connected_custody_competing_call_refuses_before_slot_and_attach(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    fx = search_owner_world
    (original_root, derived_root, observed, runtime, definition,
     collaborator, transport, client, prepared) = _custody_world(
        tmp_path, monkeypatch, fx, "custody-competing")
    try:
        pool = psl.ServingOperationSlots(total=1, per_principal=1)
        trace, opens, binds = [], [], []
        nested_outcome = []
        real_gate = serving.psst.project_readiness
        real_bind = query._bind_retained_rerank_composition
        real_slot_release = psl.ServingOperationSlot.release

        created_pairs = []
        real_acquire = stores.ExistingStorePair.acquire

        def acquire_pair(self, original_root, derived_root):
            created_pairs.append(self)
            return real_acquire(self, original_root, derived_root)

        def gate(*args, **kwargs):
            assert kwargs["snapshot"] is observed
            trace.append(("readiness", pool._active))
            return real_gate(*args, **kwargs)

        def bind(value, request_id, operation_end):
            # The controlled phase: a competing second call on the same
            # custodian while the first request's reservation is held.
            assert value is prepared and request_id == REQUEST_ID
            nested = _connected(
                fx, handoff, end, pool, composition=prepared,
                store_custody=custody, store_roots=roots,
                snapshot_observation=observed)
            nested_outcome.append((nested, len(opens), pool._active, len(created_pairs)))
            binds.append(operation_end)
            trace.append(("bind", pool._active))
            return real_bind(value, request_id, operation_end)

        def release_slot(slot):
            trace.append(("release", pool._active))
            return real_slot_release(slot)

        monkeypatch.setattr(serving.psst, "project_readiness", gate)
        monkeypatch.setattr(query, "_bind_retained_rerank_composition", bind)
        monkeypatch.setattr(stores.ExistingStorePair, "acquire", acquire_pair)
        monkeypatch.setattr(psl.ServingOperationSlot, "release", release_slot)
        _observe_opens(monkeypatch, opens,
                       observe=lambda phase: trace.append((phase, pool._active)))

        end = time.monotonic() + 30.0
        custody = stores.SearchStoreCustody()
        roots = config.ServingStoreRootsConfig(
            originals=original_root, derived=derived_root,
            snapshots=str(fx["root"]))
        handoff, _, counts, owner, peer, _body, _trailing = serving._input_owner_search(
            tmp_path, monkeypatch, fx, "custody-competing", end=end)
        try:
            assert type(handoff) is serving.sio.ServingInputHandoff
            result = _connected(
                fx, handoff, end, pool, composition=prepared,
                store_custody=custody, store_roots=roots,
                snapshot_observation=observed)
        finally:
            owner.close()
            peer.close()

        # The competing call ran its gate under the held first slot,
        # kept the existing fixed generic route result, and reached no
        # second reservation, slot, open or attachment.
        nested_result, nested_opens, nested_pool, nested_pairs = nested_outcome[0]
        assert nested_result == _fixed_refusal()
        assert nested_opens == 0
        assert nested_pool == 1
        assert nested_pairs == 0
        assert ("readiness", 1) in trace
        assert trace.count(("readiness", 0)) == 1
        assert len(created_pairs) == 1
        attached = created_pairs[0]
        assert attached.end is end
        assert custody.pair is None
        # The first operation is unchanged: the real search released.
        assert type(result) is psrt.OnlineSearchRouteResult
        assert result.request_id == REQUEST_ID and result.status == psrt.STATUS_SUCCESS
        assert opens == [
            ("open-original", original_root, end),
            ("open-derived", derived_root, end)]
        assert binds == [end]
        assert pool._active == 0 and pool._live == set() and pool._principals == {}
        assert attached.original._owner.fds == attached.derived._owner.fds == set()
    finally:
        client.close()
        transport.close()


def test_connected_custody_pending_cleanup_latches_and_retry_resumes(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    fx = search_owner_world
    (original_root, derived_root, observed, runtime, definition,
     collaborator, transport, client, prepared) = _custody_world(
        tmp_path, monkeypatch, fx, "custody-pending")
    try:
        pool = psl.ServingOperationSlots(total=1, per_principal=1)
        trace, opens, staged, dispatch_ends = [], [], [], []
        real_gate = serving.psst.project_readiness
        real_bind = query._bind_retained_rerank_composition
        real_pin = serving.pin.PinOwner._acquire_admitted_online_route
        real_pin_close = serving.pin.PinOwner.close
        real_query = query_request._execute_admitted_online_query_route
        real_dispatch = client.rerank
        real_stage = serving.psw.stage_search_response_wire
        real_original_close = OriginalStore.close
        real_derived_close = DerivedStore.close
        real_slot_release = psl.ServingOperationSlot.release

        created_pairs = []
        expected_admissions = []
        busy = {}
        real_acquire = stores.ExistingStorePair.acquire

        def acquire_pair(self, original_root, derived_root):
            created_pairs.append(self)
            return real_acquire(self, original_root, derived_root)

        def gate(*args, **kwargs):
            assert kwargs["snapshot"] is observed
            trace.append(("readiness", pool._active))
            return real_gate(*args, **kwargs)

        def bind(value, request_id, operation_end):
            assert value is prepared
            assert request_id in (REQUEST_ID, request_id2)
            trace.append(("bind", pool._active))
            return real_bind(value, request_id, operation_end)

        def acquire_pin(owner, admission, original, derived, root, **kwargs):
            assert admission in expected_admissions
            assert kwargs["expected_snapshot_id"] == observed.snapshot_id
            assert kwargs["expected_generation"] == 1
            trace.append(("pin", pool._active))
            return real_pin(owner, admission, original, derived, root, **kwargs)

        def run_query(admission, owner, original, derived, root, encoder, **kwargs):
            assert admission in expected_admissions
            assert kwargs["composition"].request_id in (REQUEST_ID, request_id2)
            trace.append(("query", pool._active))
            return real_query(admission, owner, original, derived, root, encoder,
                              **kwargs)

        def close_pin(owner):
            trace.append(("pin-close", pool._active))
            return real_pin_close(owner)

        def dispatch(request, operation_end):
            assert request.request_id in (REQUEST_ID, request_id2)
            dispatch_ends.append(operation_end)
            trace.append(("worker", pool._active))
            return real_dispatch(request, operation_end)

        def stage(response, byte_ceiling):
            trace.append(("stage", pool._active))
            out = real_stage(response, byte_ceiling)
            staged.append(out)
            return out

        def close_original(original):
            pair = created_pairs[-1]
            if original is pair.original:
                trace.append(("original-close", pool._active))
                if len(created_pairs) == 1:
                    if pair.original._closed:
                        # The quiescent retry's clean repeat close:
                        # the derived closed first.
                        assert pair.derived._closed is True
                    else:
                        assert pair.derived._closed is False
                else:
                    assert pair.derived._closed is True
            return real_original_close(original)

        def close_derived(derived):
            pair = created_pairs[-1]
            if derived is pair.derived:
                trace.append(("derived-close", pool._active))
                if len(created_pairs) == 1:
                    if pair.original._closed:
                        # The quiescent retry re-closes the known-open
                        # derived after the original already closed.
                        assert pair.derived._closed is False
                    else:
                        # The real busy-read guard holds during the
                        # first operation's cleanup: the derived close
                        # reports store busy and the handle stays
                        # known-open.
                        assert pair not in busy
                        busy[pair] = derived._read_guard
                        assert busy[pair].acquire(blocking=False)
                else:
                    assert pair.original._closed is False
            return real_derived_close(derived)

        def release_slot(slot):
            pair = created_pairs[-1]
            trace.append(("release", pool._active))
            if len(created_pairs) == 1:
                assert pair.original._closed is True
                assert pair.derived._closed is False
            else:
                assert pair.original._closed and pair.derived._closed
            return real_slot_release(slot)

        def monotonic():
            if trace and trace[-1][0] == "release":
                trace.append(("final-cutoff", pool._active))
            return time.monotonic()

        monkeypatch.setattr(serving.psst, "project_readiness", gate)
        monkeypatch.setattr(query, "_bind_retained_rerank_composition", bind)
        monkeypatch.setattr(serving.pin.PinOwner, "_acquire_admitted_online_route",
                            acquire_pin)
        monkeypatch.setattr(query_request, "_execute_admitted_online_query_route",
                            run_query)
        monkeypatch.setattr(serving.pin.PinOwner, "close", close_pin)
        monkeypatch.setattr(client, "rerank", dispatch)
        monkeypatch.setattr(serving.psw, "stage_search_response_wire", stage)
        monkeypatch.setattr(stores.ExistingStorePair, "acquire", acquire_pair)
        monkeypatch.setattr(OriginalStore, "close", close_original)
        monkeypatch.setattr(DerivedStore, "close", close_derived)
        monkeypatch.setattr(psl.ServingOperationSlot, "release", release_slot)
        monkeypatch.setattr(pss, "time", SimpleNamespace(monotonic=monotonic))
        _observe_opens(monkeypatch, opens,
                       observe=lambda phase: trace.append((phase, pool._active)))

        end = time.monotonic() + 30.0
        request_id2 = REQUEST_ID + "-custody-2"
        custody = stores.SearchStoreCustody()
        roots = config.ServingStoreRootsConfig(
            originals=original_root, derived=derived_root,
            snapshots=str(fx["root"]))
        handoff, _, counts, owner, peer, _body, _trailing = serving._input_owner_search(
            tmp_path, monkeypatch, fx, "custody-pending", end=end)
        expected_admissions.append(handoff.route_admission)
        try:
            result = _connected(
                fx, handoff, end, pool, composition=prepared,
                store_custody=custody, store_roots=roots,
                snapshot_observation=observed)
        finally:
            owner.close()
            peer.close()

        # The real search ran to completion, but the ordinary release
        # failure withholds the successful bytes and the pending pair
        # stays latched on the caller-held custodian.
        assert len(created_pairs) == 1
        attached = created_pairs[0]
        assert attached.end is end
        assert result == _fixed_refusal()
        assert len(staged) == 1
        assert len(collaborator.starts) == 1
        assert custody.pair is attached
        assert attached.original._closed is True
        assert attached.original._owner.fds == set()
        assert attached.derived._closed is False
        assert len(attached.derived._owner.fds) == 5
        assert pool._active == 0 and pool._live == set() and pool._principals == {}
        assert opens == [
            ("open-original", original_root, end),
            ("open-derived", derived_root, end)]
        assert dispatch_ends == [end]
        full_trace = [
            ("readiness", 0), ("bind", 1), ("open-original", 1),
            ("open-derived", 1), ("pin", 1), ("query", 1), ("worker", 1),
            ("pin-close", 1), ("stage", 1), ("derived-close", 1),
            ("original-close", 1), ("release", 1), ("final-cutoff", 0)]
        assert trace == full_trace
        # The quiescent caller retry closes the known-open handle and
        # frees only the same held pair.
        busy[attached].release()
        custody.retry_release()
        assert custody.pair is None
        assert attached.derived._closed is True
        assert attached.derived._owner.fds == set()
        assert attached.derived._owner.unknown == set()

        # The eventual real resumed search after the confirmed cleanup:
        # a fresh pair under its own distinct end, detached again.
        end2 = time.monotonic() + 30.0
        assert end2 > end
        handoff2, _, counts2, owner2, peer2 = serving._handoff_search(
            tmp_path, monkeypatch, fx, "custody-resume", end=end2,
            request_id=request_id2)
        expected_admissions.append(handoff2.route_admission)
        try:
            result2 = _connected(
                fx, handoff2, end2, pool, composition=prepared,
                store_custody=custody, store_roots=roots,
                snapshot_observation=observed, request_id=request_id2)
        finally:
            owner2.close()
            peer2.close()
        assert len(created_pairs) == 2
        attached2 = created_pairs[1]
        assert attached2 is not attached
        assert attached2.end is end2 and attached2.end is not end
        assert custody.pair is None
        assert type(result2) is psrt.OnlineSearchRouteResult
        assert result2.request_id == request_id2
        assert result2.status == psrt.STATUS_SUCCESS
        assert len(staged) == 2 and result2.payload is staged[1].payload
        assert opens[2:] == [
            ("open-original", original_root, end2),
            ("open-derived", derived_root, end2)]
        assert dispatch_ends == [end, end2]
        document2 = json.loads(result2.payload)
        assert document2["request_id"] == request_id2
        assert document2["snapshot_id"] == observed.snapshot_id
        assert document2["retrieval_mode"] == serving.sor.MODE_RERANKED
        assert [(hit["document_id"], hit["rerank_score"])
                for hit in document2["hits"]] == [("a", 0.5), ("c", 0.25)]
        assert counts2["capture"] == counts2["admit"] == counts2["match"] == 1
        assert transport.live_operations() == ()
        assert pool._active == 0 and pool._live == set() and pool._principals == {}
        assert attached2.original._owner.fds == attached2.derived._owner.fds == set()
    finally:
        client.close()
        transport.close()


@pytest.mark.parametrize("control", [
    "mixed-pair", "mixed-roots", "mixed-borrowed", "missing-custody",
    "missing-roots", "foreign-custody", "foreign-roots",
    "mismatched-snapshot", "pending-custody", "unready",
    "unready-missing-roots", "slot-full",
])
def test_connected_custody_input_controls_reach_zero_typed_opens(
        search_owner_world, tmp_path, monkeypatch, control):  # noqa: F811
    fx = search_owner_world
    original_root, derived_root = _approved_roots(fx)
    end = time.monotonic() + 30.0
    handoff, _, _, owner, peer = serving._handoff_search(
        tmp_path, monkeypatch, fx, "custody-input", end=end)
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    custody = stores.SearchStoreCustody()
    roots = config.ServingStoreRootsConfig(
        originals=original_root, derived=derived_root,
        snapshots=str(fx["root"]))
    if control == "mismatched-snapshot":
        roots = config.ServingStoreRootsConfig(
            originals=original_root, derived=derived_root,
            snapshots=str(fx["root"]) + "/nested")
    kwargs = dict(store_custody=custody, store_roots=roots)
    if control == "unready-missing-roots":
        # The incomplete custody form paired with the unavailable
        # readiness: the fixed unavailable response must retain
        # precedence over the generic form refusal.
        kwargs["store_roots"] = None
    pair = None
    pending_pair = None
    pending_held = False
    occupied = None
    if control == "mixed-pair":
        pair = stores.ExistingStorePair(end)
        kwargs["store_pair"] = pair
    elif control == "mixed-roots":
        kwargs["original_root"] = original_root
        kwargs["derived_root"] = derived_root
    elif control == "mixed-borrowed":
        kwargs["originals"] = fx["d"]["store"]
        kwargs["derived"] = fx["d"]["derived"]
    elif control == "missing-custody":
        kwargs["store_custody"] = None
    elif control == "missing-roots":
        kwargs["store_roots"] = None
    elif control == "foreign-custody":
        kwargs["store_custody"] = object()
    elif control == "foreign-roots":
        kwargs["store_roots"] = object()
    elif control == "pending-custody":
        # A retained attached pair whose known-open handle came from a
        # failed cleanup: the pending custody refuses before the slot.
        pending_pair = stores.ExistingStorePair(end)
        pending_pair.acquire(original_root, derived_root)
        pending_held = pending_pair.derived._read_guard.acquire(blocking=False)
        assert pending_held
        with pytest.raises(stores.StorePairError):
            pending_pair.release()
        custody.attach(pending_pair)
        assert pending_pair.original._closed is True
        assert pending_pair.derived._closed is False
    elif control == "slot-full":
        occupied = psl.admit_serving_operation(handoff.route_admission, pool)
        assert type(occupied) is psl.ServingOperationSlot
    try:
        def unexpected(*args, **kwargs):
            pytest.fail("the bounded custody control reached later work")

        opens = []
        _observe_opens(monkeypatch, opens)
        monkeypatch.setattr(query, "_bind_retained_rerank_composition", unexpected)
        monkeypatch.setattr(
            psrt, "_execute_admitted_online_search_route_admitted", unexpected)
        outcome = _connected(
            fx, handoff, end, pool,
            ready=control not in ("unready", "unready-missing-roots"),
            **kwargs)
        if control in ("unready", "unready-missing-roots"):
            assert outcome == prw.make_profile_unavailable_refusal(REQUEST_ID)
        elif control == "slot-full":
            assert outcome == prw.RouteRefusalWire(
                429, "capacity-exhausted", "capacity unavailable", REQUEST_ID, None)
        else:
            assert outcome == _fixed_refusal()
        assert opens == []
        assert pool._active == int(occupied is not None)
        assert pool._live == ({occupied} if occupied is not None else set())
        if control == "pending-custody":
            # The pending custody is untouched: the latched pair stays
            # reachable and no slot or open work occurred.
            assert custody.pair is pending_pair
            assert pending_pair.derived._closed is False
            pending_pair.derived._read_guard.release()
            pending_held = False
            custody.retry_release()
            assert custody.pair is None
            assert pending_pair.derived._closed is True
            assert pending_pair.derived._owner.fds == set()
        elif control in ("unready", "unready-missing-roots", "slot-full"):
            # No custody work occurred: no pair was attached, and the
            # reservation is free (never taken, or released without a
            # pair).
            assert custody.pair is None
            custody.reserve()
            custody.settle()
            assert custody.pair is None
        else:
            assert custody.pair is None
    finally:
        owner.close()
        peer.close()
        if occupied is not None:
            occupied.release()
        if pending_held:
            pending_pair.derived._read_guard.release()
