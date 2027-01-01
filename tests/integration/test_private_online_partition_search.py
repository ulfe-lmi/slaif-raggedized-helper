"""Checked search over a synthetic mixed partition with one withdrawn revision."""

import json
import time
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import test_private_online_search_route as routes
import test_private_online_serving_search_store_pair as pairs
from test_private_online_search_owner import (
    search_owner_world,  # noqa: F401
    short_titled_product,  # noqa: F401
)

from slaif_raggedized_helper import provenance_records as records

_SCOPE_WIRE = (503, "scope-unavailable", "query scope unavailable")
_INTERNAL_WIRE = (500, "route-internal", "internal route failure")
_DEADLINE_WIRE = (504, "deadline-exceeded", "deadline exceeded")


@pytest.mark.parametrize(("entry", "fault", "expected"), [
    ("raw", None, _SCOPE_WIRE),
    ("admitted", None, _SCOPE_WIRE),
    ("owned", None, _SCOPE_WIRE),
    ("owned", "store-close", _INTERNAL_WIRE),
    ("admitted", "pin-close", _INTERNAL_WIRE),
    ("admitted", "policy-change", _INTERNAL_WIRE),
    ("admitted", "binding-change", _INTERNAL_WIRE),
    ("admitted", "late", _DEADLINE_WIRE),
    ("admitted", "lookalike", _INTERNAL_WIRE),
    ("admitted", "subclass", _INTERNAL_WIRE),
    ("admitted", "interrupt", None),
])
def test_mixed_partition_search_refusal(search_owner_world, tmp_path, monkeypatch,  # noqa: F811
                                        entry, fault, expected):
    fx = search_owner_world
    rows = fx["held"].data.row_map.rows
    assert len(rows) == 2 and rows[0].partition_id == rows[1].partition_id
    target = next(
        item for item in fx["membership_entries"] if item.revision_id == rows[0].revision_id
    )
    scope = records.admit_record("Scope", target.scope_bytes)
    documents = routes._policy_documents(
        fx["membership_entries"],
        withdraw=(scope.document_id, (target.revision_id, target.source_scope_sha256)),
    )
    root, _, reader, _ = routes._policy_world(
        tmp_path, monkeypatch, "partition-search", routes.SEARCH_PRINCIPAL, documents)
    runtime, definition = routes.native_fixture(tmp_path)
    _, collaborator, transport, client, composition = routes._transport_setup(
        tmp_path, definition, runtime)
    end = time.monotonic() + 30.0
    closed, boundaries, encodes = [], [], []
    routes._tracking_prepare(monkeypatch, boundaries)
    routes._counted_encode(fx["encoder"], encodes, monkeypatch)
    scorers = routes._scorer_spies(monkeypatch)
    stage = Mock(side_effect=AssertionError("unexpected search response staging"))
    monkeypatch.setattr(routes.psw, "stage_search_response_wire", stage)
    owner_module = routes.psrt.poso
    project = Mock(side_effect=AssertionError("unexpected search response projection"))
    monkeypatch.setattr(owner_module.search_result, "project_search_response", project)
    close = routes.pin.PinOwner.close
    interrupt = KeyboardInterrupt("synthetic pin close interruption")
    admission = None

    def close_pin(owner):
        close(owner)
        closed.append(owner.state)
        if fault == "pin-close":
            raise routes.pin.PinError("synthetic cleanup refusal")
        if fault == "interrupt":
            raise interrupt
        if fault == "policy-change":
            payload = routes.encode_policy([routes.SEARCH_PRINCIPAL], [])
            routes._publish_selection(root, 2, payload)
        if fault == "binding-change":
            object.__setattr__(admission, "end", end - 1.0)

    monkeypatch.setattr(routes.pin.PinOwner, "close", close_pin)
    if fault == "late":
        monkeypatch.setattr(routes.psrt, "time", SimpleNamespace(
            monotonic=lambda: end if closed else time.monotonic()))
    if fault in ("lookalike", "subclass"):
        class ScopeSubclass(owner_module.query.ScopeUnavailableError):
            pass

        error = (ValueError("query scope unavailable") if fault == "lookalike"
                 else ScopeSubclass("query scope unavailable"))
        monkeypatch.setattr(owner_module.query_request, "_execute_admitted_online_query_route",
                            Mock(side_effect=error))

    try:
        if entry == "raw":
            out = routes._route(fx, routes._search_doc(), reader, end, composition)
        elif entry == "owned":
            serving = pairs.serving
            handoff, _, _, sock, peer = serving._handoff_search(
                tmp_path, monkeypatch, fx, "owned-partition-search", end=end, reader=reader)
            pool = pairs.psl.ServingOperationSlots(total=1, per_principal=1)
            pair = pairs.stores.ExistingStorePair(end)
            original_root, derived_root = pairs._approved_roots(fx)
            original_close = pairs.OriginalStore.close

            def close_original(original):
                original_close(original)
                if original is pair.original and fault == "store-close":
                    raise OSError("synthetic store close refusal")

            monkeypatch.setattr(pairs.OriginalStore, "close", close_original)
            with sock, peer:
                out = pairs._connected(
                    fx, handoff, end, pool, composition=composition,
                    store_pair=pair, original_root=original_root, derived_root=derived_root)
            assert pair.original._closed and pair.derived._closed
            assert pool._active == 0
        else:
            admission = routes._route_admission(
                routes._search_doc(), reader, routes.rob.OnlineRoute.SEARCH, end)
            if fault == "interrupt":
                with pytest.raises(KeyboardInterrupt) as caught:
                    routes._route_admitted(fx, admission, end, composition)
                assert caught.value is interrupt
            else:
                out = routes._route_admitted(fx, admission, end, composition)

        if expected is not None:
            status, code, message = expected
            assert out == routes.prw.RouteRefusalWire(
                status, code, message, routes.REQUEST_ID, None)
            body = json.dumps(
                {"code": code, "message": message, "request_id": routes.REQUEST_ID},
                separators=(",", ":"),
            ).encode()
            rendered = routes.prw.render_refusal_document(
                out, routes.REQUEST_ID, routes.BYTE_CEILING)
            assert rendered == routes.prw.RefusalDocument(status, body)
        assert closed == ["CLOSED"]
        assert boundaries == ([] if fault in ("lookalike", "subclass") else ["before_encode"])
        assert not encodes and not any(scorers.values()) and not collaborator.starts
        stage.assert_not_called()
        project.assert_not_called()
    finally:
        client.close()
        transport.close()
