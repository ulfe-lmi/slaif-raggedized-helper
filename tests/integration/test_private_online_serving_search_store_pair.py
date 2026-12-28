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
               snapshot_observation=None, **resources):
    selected, snapshot, gateway, profile, fallback = serving._ready_connected_facts(
        fx["final1"], 1)
    if snapshot_observation is not None:
        snapshot = snapshot_observation
    data = fx["d"]
    return pss._execute_connected_serving_search_operation(
        handoff, REQUEST_ID, end=end, slots=pool, store_root=str(fx["root"]),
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
