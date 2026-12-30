"""The checked connection samples current plan evidence before readiness."""

from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_annotation_authority as annotation
from slaif_raggedized_helper import private_online_serving_current_recheck as current
from slaif_raggedized_helper.private_online_serving_plan import ServingPlanReference

import test_private_online_serving_annotation_authority as authority_fixture
import test_private_online_serving_current_readiness as status
import test_private_online_serving_plan_journey as plan
from test_private_online_serving_plan_journey import (  # noqa: F401
    declaration,
    journey,
    search_owner_world,
    short_titled_product,
)


def _status_wire(code, body):
    return status._head_bytes(code, status.hpr.CONTENT_STATUS, len(body)) + body


def test_checked_loopback_readiness_tracks_current_files(journey, monkeypatch):  # noqa: F811
    startup_end = time.monotonic() + 28.0
    supply = plan._prepare(journey, monkeypatch, startup_end, [], {})
    assert type(supply) is plan.operator.PreparedServingOperatorSupply
    journey.cleanup.callback(supply.startup_rerank.client.close)
    prepared = supply.prepared
    holders = {
        name: getattr(supply, name)
        for name in ("search_store_custody", "answer_store_custody", "span_store_custody")
    }
    fixture = SimpleNamespace(
        prepared=prepared, gateway=supply.startup_gateway, rerank=supply.startup_rerank,
        holders=holders, world=journey.world, fx=journey.fx, cleanup=journey.cleanup,
    )
    checked = plan.checked
    health, ready = checked._status_requests()
    wrong_method = status._ready_head_wrong_method(
        b"Bearer " + checked.search_fixture.serving.SUPPLIED,
    )
    state = checked._observe_launch(
        fixture, monkeypatch, [ready, wrong_method, health, ready, ready, health],
    )
    listeners, checks, policy_reads = [], [], []
    real_turn = checked.entry_fixture.turn.serve_private_serving_turn
    real_recheck = current.recheck_serving_current
    gateway_path = Path(journey.row["gateway_current"]["path"])
    rerank_path = Path(journey.row["rerank_current"]["path"])
    gateway_bytes = gateway_path.read_bytes()

    def observe_recheck(pins, **kwargs):
        assert kwargs["policy_observation"] is prepared.policy_observation
        assert kwargs["policy"] is prepared.policy
        assert kwargs["end"] is state.accepted[-1][2] and kwargs["end"] is not startup_end
        for field in ("store_root", "expected_snapshot_id", "expected_generation", "composition"):
            assert kwargs[field] is state.inst["process_kwargs"][field]
        assert type(pins) is current.ServingCurrentPins
        assert (pins.gateway_path, pins.gateway_sha256) == (
            str(gateway_path), journey.row["gateway_current"]["sha256"],
        )
        assert (pins.rerank_path, pins.rerank_sha256) == (
            str(rerank_path), journey.row["rerank_current"]["sha256"],
        )
        result = real_recheck(pins, **kwargs)
        checks.append((len(state.accepted), result))
        return result

    def advancing_turn(listener, **kwargs):
        listeners.append(listener)
        result = real_turn(listener, **kwargs)
        if len(listeners) == 1:
            # The disposable Gateway evidence retains its JSON value with changed bytes.
            gateway_path.write_bytes(gateway_bytes + b"\n")
        elif len(listeners) == 4:
            # The next readiness request sees the original Gateway and an absent rerank file.
            gateway_path.write_bytes(gateway_bytes)
            rerank_path.unlink()
        return result

    monkeypatch.setattr(current, "recheck_serving_current", observe_recheck)
    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", advancing_turn)
    status._observation_spy(monkeypatch, policy_reads)

    assert plan.lifetime.run_and_release_serving_supply(supply) is plan.Outcome.CLEAN_STOP
    assert state.entry_result.kind == plan.launch.process.KIND_STOPPED
    assert len(state.stop_checks) == len(state.leases) == 1
    listener, = state.inst["listeners"]
    assert listeners == [listener] * 6
    assert checks == [(1, True), (4, False), (5, False)]
    assert len(policy_reads) == 3
    for (reader, kwargs, _), index in zip(policy_reads, (0, 3, 4), strict=True):
        assert reader is prepared.resources.reader
        assert kwargs["end"] is state.accepted[index][2]

    peers = state.inst["peers"]
    wires = [status._read_all(peer) for peer in peers]
    assert wires[0] == _status_wire(200, b"ready")
    bad_request = status._refusal_document(
        400, "method-not-allowed", "request invalid", state.accepted[1][1],
    )
    bad_request_head = status._head_bytes(400, status.hpr.CONTENT_JSON, len(bad_request))
    assert wires[1] == bad_request_head + bad_request
    assert wires[2] == wires[5] == _status_wire(200, b"alive")
    assert wires[3] == wires[4] == _status_wire(503, b"unavailable")

    checked._assert_cleanup(state, fixture)
    startup_pair, = state.pairs
    checked._assert_pair_closed(startup_pair)
    assert prepared.resources.startup_resources.resources.resident.encoder._state == "closed"
    slots = prepared.resources.slots
    assert slots._active == slots._answer_active == 0
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in holders.values())
    assert state.inst["leaf_calls"] == state.inst["binds"] == []
    assert journey.world["collaborator"].starts == []
    assert journey.world["transport"].live_operations() == ()


@pytest.mark.parametrize(
    "case,expected_calls,expected_status",
    [
        ("list", 0, 503),
        ("short-tuple", 0, 503),
        ("tuple-subclass", 0, 503),
        ("foreign-reference", 0, 503),
        ("incomplete-reference", 0, 503),
        ("ordinary-failure", 1, 503),
        ("refusal", 1, 503),
        ("truthy", 1, 503),
        ("ordinary-observer", 0, 200),
        ("no-references", 0, 200),
        ("unavailable-startup", 0, 503),
        ("interruption", 1, None),
        ("crossed-end", 1, None),
    ],
)
def test_ready_connection_preserves_binding_and_refusal_semantics(
    tmp_path, monkeypatch, case, expected_calls, expected_status,
):
    class ReferenceTuple(tuple):
        pass

    root = status._policy_root(tmp_path, "policy")
    reader = status.ppc.PolicyCaptureReader(str(root))
    selection, facts = status._ready_facts()
    approved_path, pin = authority_fixture._approved_file(
        tmp_path, authority_fixture._wire(authority_fixture._document()),
    )
    startup_end = status._end()
    approved = annotation.read_approved_serving_annotation_authority(
        approved_path, pin, startup_end,
    )
    assert type(approved) is annotation.ApprovedServingAnnotationAuthority
    gateway = ServingPlanReference(str(tmp_path / "gateway"), "a" * 64)
    rerank = ServingPlanReference(str(tmp_path / "rerank"), "b" * 64)
    references = {
        "list": [gateway, rerank],
        "short-tuple": (gateway,),
        "tuple-subclass": ReferenceTuple((gateway, rerank)),
        "foreign-reference": (gateway, SimpleNamespace(path=rerank.path, sha256=rerank.sha256)),
        "incomplete-reference": (gateway, object.__new__(ServingPlanReference)),
        "no-references": None,
    }.get(case, (gateway, rerank))
    observer = annotation._BoundAnnotationPolicyObservation(approved, startup_end, references)
    if case == "ordinary-observer":
        observer = plan._unexpected
    if case == "unavailable-startup":
        selection = facts["snapshot"] = None

    now = time.monotonic()
    end = now + 5.0
    calls = []
    interrupted = status._Interrupt()
    transport_failure = OSError("synthetic observation failure")

    def recheck(pins, **kwargs):
        nonlocal now
        calls.append((pins, kwargs))
        if case == "ordinary-failure":
            raise transport_failure
        if case == "interruption":
            raise interrupted
        if case == "crossed-end":
            now = end + 1.0
            return True
        return 1 if case == "truthy" else False

    monkeypatch.setattr(current, "recheck_serving_current", recheck)
    if case == "crossed-end":
        monkeypatch.setattr(time, "monotonic", lambda: now)
    owner, peer = status._pair()
    with owner, peer:
        peer.sendall(status._ready_head())
        kwargs = dict(reader=reader, selection=selection, policy_observation=observer, **facts)
        if case == "interruption":
            with pytest.raises(status._Interrupt) as raised:
                status._call(owner, end, **kwargs)
            assert raised.value is interrupted
        else:
            result = status._call(owner, end, **kwargs)
            if case == "crossed-end":
                assert result.kind == status.conn.KIND_WITHHELD
                assert result.reason == status.pooa._DEADLINE_EXPIRED
            else:
                assert result.kind == status.conn.KIND_COMPLETE and result.reason is None
        expected_body = b"ready" if expected_status == 200 else b"unavailable"
        expected_wire = b"" if expected_status is None else _status_wire(
            expected_status, expected_body,
        )
        assert status._read_all(peer) == expected_wire
        assert owner.fileno() == -1
    assert len(calls) == expected_calls
    for pins, kwargs in calls:
        assert pins == current.ServingCurrentPins(
            gateway.path, gateway.sha256, rerank.path, rerank.sha256,
        )
        assert kwargs["end"] is end and kwargs["policy_observation"] is observer
