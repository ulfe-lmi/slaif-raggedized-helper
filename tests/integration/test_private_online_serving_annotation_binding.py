"""Operation-scoped annotation observations through private serving connections."""

from dataclasses import FrozenInstanceError
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

import test_private_online_serving_annotation_authority as approval
import test_private_online_serving_connection as connected
import test_private_online_serving_launch as launcher
from test_private_online_serving_launch import (  # noqa: F401
    app_data,
    declaration,
    prepared_launch,
    search_owner_world,
    short_titled_product,
)

authority = approval.authority


def _record_reads(monkeypatch, path):
    seen = []
    read = approval.checked_file._read_checked

    def checked(candidate, end, cap, refusal):
        if candidate == path:
            seen.append(end)
        return read(candidate, end, cap, refusal)

    monkeypatch.setattr(approval.checked_file, "_read_checked", checked)
    return seen


def _annotation_clock(monkeypatch, monotonic):
    clock = SimpleNamespace(monotonic=monotonic)
    for module in (approval.checked_file, approval.commands, approval.publication):
        monkeypatch.setattr(module, "time", clock)


def _assert_ends(seen, *expected):
    assert len(seen) == len(expected)
    assert all(actual is end for actual, end in zip(seen, expected, strict=True))


@pytest.fixture
def approved_callback(tmp_path, monkeypatch):
    raw = approval._wire(approval._document())
    path, pin = approval._approved_file(tmp_path, raw)
    seen = _record_reads(monkeypatch, path)
    startup_end = connected._end()
    approved = authority.read_approved_serving_annotation_authority(path, pin, startup_end)
    assert approved is not None
    startup = approved.bind(startup_end)
    _assert_ends(seen, startup_end)
    return SimpleNamespace(
        path=path, raw=raw, pin=pin, seen=seen, startup_end=startup_end, startup=startup,
    )


def test_fresh_binding_keeps_approval_and_independent_ends(approved_callback, monkeypatch):
    fx = approved_callback
    now = fx.startup_end
    _annotation_clock(monkeypatch, lambda: now)
    first_end, second_end = now + 5.0, now + 10.0
    first = authority._bind_operation_policy_observation(fx.startup, first_end)
    second = authority._bind_operation_policy_observation(fx.startup, second_end)
    assert first is not second and first is not fx.startup and second is not fx.startup
    _assert_ends(fx.seen, fx.startup_end)
    assert "<redacted>" in repr(first)
    assert fx.path not in repr(first) and fx.pin not in repr(first)
    with pytest.raises(FrozenInstanceError):
        first._end = second_end

    class OtherObserver(type(fx.startup)):
        def __call__(self):
            return "synthetic observation"

    other = OtherObserver(fx.startup._approved, fx.startup_end)
    assert authority._bind_operation_policy_observation(other, second_end) is other
    assert other() == "synthetic observation"
    assert first() == second() == approval.POLICY
    approval._refused(fx.startup)
    Path(fx.path).write_bytes(fx.raw + b" ")
    approval._refused(second)
    Path(fx.path).write_bytes(fx.raw)
    now = first_end
    approval._refused(first)
    assert second() == approval.POLICY
    _assert_ends(
        fx.seen, fx.startup_end, first_end, second_end, fx.startup_end,
        second_end, first_end, second_end,
    )


def _wire_request(route):
    if route == "span":
        return connected._revision_head(connected.REVISION_ID + "/spans/" + "f" * 64)
    body = (connected._search_request_body() if route == "search"
            else connected._answer_request_body())
    return connected._raw_head("POST", "/v1/" + route, [
        (b"Host", b"synthetic-014"),
        (b"Authorization", connected.AUTH),
        (b"Content-Length", str(len(body)).encode("ascii")),
    ]) + body


@pytest.fixture
def reader(tmp_path):
    principal = (connected.PRINCIPAL_ID, connected.VERIFIER,
                 ("answer", "search", "sources:read"), connected.CORPORA,
                 connected.VERSIONS, connected.LABELS)
    root, payload = connected._install_policy(tmp_path, "policy", [principal], [])
    connected._publish_selection(root, connected.EPOCH, payload)
    return connected.capture.PolicyCaptureReader(str(root))


@pytest.mark.parametrize("route", ["search", "answer", "span"])
@pytest.mark.parametrize("source", ["approved", "unrelated", "absent"])
def test_connected_dispatch_observer(
    route, source, reader, approved_callback, monkeypatch,
):
    fx = approved_callback
    end = fx.startup_end + 5.0
    _annotation_clock(monkeypatch, lambda: fx.startup_end)
    calls = []

    def unrelated():
        calls.append("unrelated")
        return "synthetic observation"

    incoming = {"approved": fx.startup, "unrelated": unrelated, "absent": None}[source]
    payload = b'{"observed":true}'
    owner_module, name, result = {
        "search": (
            connected.pssr, "_execute_connected_serving_search_operation",
            connected.psr.OnlineSearchRouteResult(
                connected.REQUEST_ID, connected.psr.STATUS_SUCCESS, payload),
        ),
        "answer": (
            connected.psoa, "execute_online_serving_answer",
            connected.par.OnlineAnswerRouteResult(
                connected.REQUEST_ID, connected.par.STATUS_SUCCESS, payload),
        ),
        "span": (
            connected.pssp, "read_online_serving_source_span",
            connected.psrc.OnlineSourceRouteResult(
                connected.REQUEST_ID, connected.psrc.STATUS_SUCCESS, payload),
        ),
    }[route]

    def observe(handoff, *args, policy_observation, **kwargs):
        assert handoff.end is end
        _assert_ends(fx.seen, fx.startup_end)
        calls.append(route)
        if source == "approved":
            assert policy_observation is not incoming
            assert policy_observation() == approval.POLICY
            _assert_ends(fx.seen, fx.startup_end, end)
        else:
            assert policy_observation is incoming
            if policy_observation is not None:
                assert policy_observation() == "synthetic observation"
            _assert_ends(fx.seen, fx.startup_end)
        return result

    monkeypatch.setattr(owner_module, name, observe)
    owner, peer = connected._pair()
    with owner, peer:
        peer.sendall(_wire_request(route))
        outcome = connected._call(
            owner, end, reader=reader, policy_observation=incoming,
            expected_snapshot_id=connected.SNAPSHOT_ID, selection=connected._selection(),
            snapshot=connected._snapshot_observation(), gateway=connected._ready_gateway(),
            profile=connected._ready_profile(),
        )
        assert outcome.kind == connected.conn.KIND_COMPLETE and owner.fileno() == -1
        connected._assert_witness_wire(peer, payload)
    assert calls == ([route, "unrelated"] if source == "unrelated" else [route])


def test_checked_observation_interruption_closes_connection(
    reader, approved_callback, monkeypatch,
):
    fx = approved_callback
    end = fx.startup_end + 5.0
    fault = KeyboardInterrupt("bounded annotation read interruption")
    calls = []

    def interrupted(path, end, cap, refusal):
        calls.append((path, end))
        raise fault

    def observe(handoff, *args, policy_observation, **kwargs):
        assert calls == []
        assert kwargs["end"] is handoff.end is end
        policy_observation()

    monkeypatch.setattr(approval.checked_file, "_read_checked", interrupted)
    monkeypatch.setattr(connected.pssp, "read_online_serving_source_span", observe)
    owner, peer = connected._pair()
    with owner, peer:
        peer.sendall(_wire_request("span"))
        with pytest.raises(KeyboardInterrupt) as caught:
            connected._call(owner, end, reader=reader, policy_observation=fx.startup)
        assert caught.value is fault and owner.fileno() == -1
        assert connected._read_all(peer) == b""
    (path, attempted_end), = calls
    assert path is fx.path and attempted_end is end


@pytest.mark.parametrize(("wire", "status"), [
    pytest.param(connected._health_head(), 200, id="health"),
    pytest.param(connected._ready_head(), 503, id="readiness"),
    pytest.param(connected._revision_head(connected.REVISION_ID), 404, id="revision"),
    pytest.param(connected._image_head(), 404, id="image"),
    pytest.param(connected._search_head_without_body_framing(), 400, id="input-refusal"),
    pytest.param(_wire_request("answer"), 503, id="answer-readiness-refusal"),
])
def test_dormant_routes_do_not_bind_or_read(
    wire, status, reader, approved_callback, monkeypatch,
):
    fx = approved_callback
    monkeypatch.setattr(authority, "_bind_operation_policy_observation", launcher._unexpected)
    owner, peer = connected._pair()
    with owner, peer:
        peer.sendall(wire)
        outcome = connected._call(
            owner, connected._end(), reader=reader, policy_observation=fx.startup,
        )
        assert outcome.kind == connected.conn.KIND_COMPLETE and owner.fileno() == -1
        assert connected._read_all(peer).startswith(f"HTTP/1.1 {status} ".encode("ascii"))
    _assert_ends(fx.seen, fx.startup_end)


def test_checked_launch_observes_startup_and_two_later_search_ends(
    request, tmp_path, monkeypatch,
):
    path, pin = approval._approved_file(tmp_path, approval._wire(approval._document()))
    seen = _record_reads(monkeypatch, path)
    prepare = launcher.launch.prepare_private_serving_launch

    def prepare_with_approval(*args, startup_end, **_fixture_authority):
        approved = authority.read_approved_serving_annotation_authority(path, pin, startup_end)
        assert approved is not None
        return prepare(
            *args, startup_end=startup_end, grants=approved.grants,
            restrictions=approved.restrictions, template_id=approved.template_id,
            policy=approved.policy, runtime=approved.runtime,
            policy_observation=approved.bind(startup_end),
        )

    monkeypatch.setattr(launcher.launch, "prepare_private_serving_launch", prepare_with_approval)
    fx = request.getfixturevalue("prepared_launch")
    startup_end = fx.prepared.inventory.end
    search = launcher.search_fixture._search_request_body()
    queue = [*launcher._status_requests(), search, search]
    state = launcher._observe_launch(fx, monkeypatch, queue)
    turn = launcher.entry_fixture.turn.serve_private_serving_turn
    read_authority = authority.read_approved_serving_annotation_authority
    timed_reads = []

    def observe_expired_startup(candidate, expected_sha256, end):
        if candidate != path:
            return read_authority(candidate, expected_sha256, end)
        assert expected_sha256 == pin
        times = []

        def observation_time():
            now = max(startup_end, time.monotonic())
            times.append(now)
            return now

        # Scope the clock to this approved file's checked read and final
        # end validation. The shared policy-selection walker keeps its
        # real clock for the rest of the serving turn.
        with monkeypatch.context() as observation:
            _annotation_clock(observation, observation_time)
            result = read_authority(candidate, expected_sha256, end)
        assert times and all(now >= startup_end for now in times)
        timed_reads.append((end, result is not None))
        return result

    def after_startup(listener, **kwargs):
        if not state.accepted:
            assert seen[0] is startup_end and len(seen) >= 2
            assert all(end is startup_end for end in seen)
        with monkeypatch.context() as operation:
            operation.setattr(
                authority, "read_approved_serving_annotation_authority", observe_expired_startup,
            )
            return turn(listener, **kwargs)

    monkeypatch.setattr(launcher.entry_fixture.turn, "serve_private_serving_turn", after_startup)
    outcome = launcher._run(fx.prepared, fx.gateway, fx.rerank, fx.holders)
    assert (outcome.kind, outcome.reason) == (launcher.launch.process.KIND_STOPPED, None)
    launcher._assert_cleanup(state, fx)

    health, ready, first, second = state.inst["peers"]
    read_wire = launcher.search_fixture._read_wire
    assert read_wire(health)[1] == b"alive"
    assert read_wire(ready)[1] == b"ready"
    search_turns = state.accepted[2:]
    first_end, second_end = [end for _, _, end in search_turns]
    assert startup_end < first_end < second_end
    for peer, (_, request_id, _) in zip((first, second), search_turns, strict=True):
        head, body = read_wire(peer)
        assert head.startswith(b"HTTP/1.1 200 ")
        parsed = json.loads(body)
        assert (parsed["status"], parsed["request_id"]) == ("success", request_id)
        assert [hit["document_id"] for hit in parsed["hits"]] == ["a", "c"]
    observers = [kwargs["policy_observation"] for _, kwargs in state.inst["leaf_calls"]]
    assert len({fx.prepared.policy_observation, *observers}) == 3
    assert [pair.end for pair in state.pairs] == [startup_end, first_end, second_end]
    later_reads = [end for end in seen if end is not startup_end]
    first_count = sum(end is first_end for end in later_reads)
    assert 0 < first_count < len(later_reads)
    _assert_ends(
        later_reads, *([first_end] * first_count),
        *([second_end] * (len(later_reads) - first_count)),
    )
    _assert_ends([end for end, _ in timed_reads], *later_reads)
    assert all(accepted for _, accepted in timed_reads)

    # The original startup observer refuses at the same simulated cutoff.
    with monkeypatch.context() as fault:
        fault.setattr(
            authority, "read_approved_serving_annotation_authority", observe_expired_startup,
        )
        approval._refused(fx.prepared.policy_observation)
    assert timed_reads[-1][0] is startup_end and timed_reads[-1][1] is False
