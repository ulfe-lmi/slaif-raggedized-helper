"""Cooperative SIGTERM for a checked synthetic plan in its own process."""

import os
import signal
import socket
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Condition, Event, current_thread, main_thread

import pytest
from test_private_online_serving_stop import _receive, _send
from test_private_rerank_classifier import _HOST
from test_private_rerank_placement import assert_lease_held
from test_private_rerank_plan_process import WAIT, case, lane, native_config  # noqa: F401
from test_private_rerank_plan_process import placement_ready, rig, staging_ready  # noqa: F401

from slaif_raggedized_helper import gpu_device_lease
from slaif_raggedized_helper.private_online_serving_stop import serving_stop_scope
from slaif_raggedized_helper.private_rerank_plan_process import RerankPlanProcessOutcome as Outcome
from slaif_raggedized_helper.private_rerank_resident import RerankResident
from slaif_raggedized_helper.private_rerank_worker import PrivateRerankWorker
from slaif_raggedized_helper.rerank_local_transport import (
    RerankLocalClient,
    RerankLocalTransport,
    RerankReadiness,
    RerankTransportRefusal,
)
from slaif_raggedized_helper.rerank_request_ownership import RUNNING, SUCCESS
from slaif_raggedized_helper.rerank_wire import (
    RerankWireExecuted,
    RerankWirePair,
    RerankWireRequest,
)

_CHILD_FD = "SLAIF_PLAN_STOP_TEST_CHILD_FD"
_START_TIMEOUT = 10
_TURN_TIMEOUT = 4
_SIGNALS = (signal.SIGINT, signal.SIGTERM)
_ACTIVE_REQUEST = "synthetic-active"


def _dispositions():
    return tuple(signal.getsignal(number) for number in _SIGNALS)


@contextmanager
def _owned_child(node, tmp_path):
    parent, child = socket.socketpair()
    with parent, child, TemporaryDirectory(prefix="rps-") as base:
        parent.settimeout(_START_TIMEOUT)
        environment = dict(
            os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            **{_CHILD_FD: str(child.fileno())},
        )
        with (tmp_path / "child.log").open("w+b") as output:
            process = subprocess.Popen(
                [sys.executable, "-B", "-m", "pytest", "-o", "addopts=", "-p",
                 "no:cacheprovider", "-o", "pythonpath=tests/unit",
                 "--basetemp", base + "/p", node],
                pass_fds=(child.fileno(),), cwd=Path(__file__).resolve().parents[2],
                env=environment, stdin=subprocess.DEVNULL, stdout=output, stderr=output,
            )
            child.close()
            try:
                with parent.makefile("rb") as stream:
                    yield process, parent, stream
                assert process.wait(timeout=_START_TIMEOUT) == 0
            except Exception:
                output.seek(0)
                diagnostics = output.read(16384).decode("utf-8", errors="replace")
                if diagnostics:
                    print(diagnostics)
                raise
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=_TURN_TIMEOUT)


def _child_case(mode, request, monkeypatch, descriptor):
    channel = socket.socket(fileno=descriptor)
    channel.settimeout(_TURN_TIMEOUT)
    request.addfinalizer(channel.close)
    settled = []

    def verify_lease_release():
        if settled:
            lease, = settled
            with pytest.raises(gpu_device_lease.DeviceLeaseRefused):
                lease.assert_owned()
            with gpu_device_lease.acquire(lease._root, _HOST, lease._device_uuid) as reclaimed:
                assert reclaimed.key == lease.key
                assert reclaimed.owner_id != lease.owner_id
                reclaimed.assert_owned()
            _send(channel, "released")

    # The existing staging fixture closes the caller's lease before this finalizer.
    request.addfinalizer(verify_lease_release)
    fixture = request.getfixturevalue("rig")
    assert current_thread() is main_thread()
    lease = fixture.params["lease"]
    assert lease.owner_pid == os.getpid()
    signal.signal(signal.SIGINT, signal.default_int_handler)
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    prior = _dispositions()
    with channel.makefile("rb") as stream:
        _serve_child(fixture, monkeypatch, mode, channel, stream, prior)
    settled.append(lease)


def _serve_child(fixture, monkeypatch, mode, channel, stream, prior):
    worker = None
    accept_thread = None
    turns = []
    handlers = set()
    handler_done = Condition()
    reply_waiting, release_reply = Event(), Event()
    consumer = current_thread()
    start, turn, score = (
        PrivateRerankWorker.start, PrivateRerankWorker.run_turn, RerankResident.score,
    )
    serve, send = RerankLocalTransport._serve, RerankLocalTransport._send

    def observe_start(candidate):
        nonlocal worker, accept_thread
        assert current_thread() is consumer
        assert all(current is not old for current, old in zip(_dispositions(), prior))
        assert start(candidate) is True
        worker = candidate
        accept_thread = worker._transport._accept_thread
        assert accept_thread.is_alive()
        _send(
            channel, "ready", pid=os.getpid(), root=str(fixture.case.lane.root),
            model="sha256:" + fixture.case.fields["classifier_artifact_sha256"],
            tokenizer=fixture.case.fields["expected_tokenizer_fingerprint"],
        )
        return True

    def observe_turn(candidate, timeout):
        assert candidate is worker and current_thread() is consumer
        result = turn(candidate, timeout)
        if result is not None:
            turns.append(result)
            if mode == "quiet" and turns == [SUCCESS]:
                with handler_done:
                    assert handler_done.wait_for(
                        lambda: worker._transport.connections == 0, timeout=_TURN_TIMEOUT,
                    )
                assert worker._work is None and worker._transport.live_operations() == ()
                _send(channel, "idle")
                _receive(stream, "signalled")
                assert stop_requested() is True
        return result

    def observe_score(resident, work):
        if work.request_id == _ACTIVE_REQUEST:
            assert mode == "active" and current_thread() is consumer
            assert worker._handoff._consumer is consumer and worker._work is work
            assert worker._transport.state(work.operation) == RUNNING
            assert worker._transport.live_operations() == ((work.operation, _ACTIVE_REQUEST),)
            assert stop_requested() is False
            _send(channel, "admitted")
            _receive(stream, "signalled")
            assert stop_requested() is True
        return score(resident, work)

    def hold_reply(conn, code, body, end):
        if code == 200 and b'"synthetic-active"' in body:
            reply_waiting.set()
            assert release_reply.wait(_TURN_TIMEOUT)
        return send(conn, code, body, end)

    def observe_handler(transport, conn, slot):
        with handler_done:
            handlers.add(current_thread())
        try:
            return serve(transport, conn, slot)
        finally:
            with handler_done:
                handler_done.notify_all()

    monkeypatch.setattr(PrivateRerankWorker, "start", observe_start)
    monkeypatch.setattr(PrivateRerankWorker, "run_turn", observe_turn)
    monkeypatch.setattr(RerankResident, "score", observe_score)
    monkeypatch.setattr(RerankLocalTransport, "_send", staticmethod(hold_reply))
    monkeypatch.setattr(RerankLocalTransport, "_serve", observe_handler)

    with serving_stop_scope() as stop_requested:
        assert stop_requested() is False
        outcome = fixture.run(stop_requested=stop_requested)
        assert stop_requested() is True
        [(served, serving_thread, wait, observer)] = fixture.serves
        assert (served, serving_thread, wait, observer) == (worker, consumer, WAIT, stop_requested)
        assert fixture.case.assemblies[0][3]["lease"] is fixture.params["lease"]
        assert worker._handoff._consumer is consumer
        assert_lease_held(fixture.device)
        transport = worker._transport
        if mode == "active":
            try:
                assert outcome is Outcome.SETTLEMENT_UNCONFIRMED
                assert reply_waiting.wait(_TURN_TIMEOUT)
                assert fixture.owner._worker is worker
                assert fixture.owner._placement._held is not None
                assert transport.connections == 1 and transport.live_operations() == ()
                assert transport.status == "running" and not worker.readiness()
                assert fixture.lifecycle.reconcile() is False
                assert_lease_held(fixture.device)
                _send(channel, "drained")
                _receive(stream, "late-refused")
            finally:
                release_reply.set()
            _receive(stream, "reply-received")
            with handler_done:
                assert handler_done.wait_for(lambda: transport.connections == 0, _TURN_TIMEOUT)
            assert fixture.lifecycle.reconcile() is True
            assert fixture.drains == [(fixture.owner, consumer, WAIT)] * 3
        else:
            assert outcome is Outcome.STOPPED
            assert fixture.drains == [(fixture.owner, consumer, WAIT)]

        assert fixture.lifecycle.reconcile() is True
        assert fixture.owner._worker is fixture.owner._placement._held is None
        assert worker._resident._closed and worker._work is None
        assert not worker._handoff._staged
        assert accept_thread is not None and not accept_thread.is_alive()
        for handler in handlers:
            handler.join(timeout=_TURN_TIMEOUT)
            assert not handler.is_alive()
        assert transport._released and transport._listener.fileno() == -1
        assert not transport.socket_path.exists()
        assert transport.owned_threads == transport.connections == 0
        assert transport.pending_count == transport.inflight_count == 0
        assert transport.queue == transport.live_operations() == ()
        assert turns == [SUCCESS] * (2 if mode == "active" else 1)
        warm_ids = (1, 3, 2) + (4,) * 8 + (2,)
        turn_ids = (1, 3, 2, 4, 5, 2)
        assert [event for event in fixture.recorder.events if event[0] == "model"] == [
            ("model", (warm_ids, warm_ids), ((1,) * 12,) * 2),
            *[("model", (turn_ids,), ((1,) * 6,))] * len(turns),
        ]
        assert_lease_held(fixture.device)

    assert all(current is old for current, old in zip(_dispositions(), prior))
    _send(channel, "settled")


def _assert_scored(reply, request):
    assert type(reply) is RerankWireExecuted
    assert reply.request_id == request.request_id
    assert reply.scores == {"pair-a": -7.5}


@pytest.mark.parametrize("mode", ["quiet", "active"])
def test_sigterm(mode, request, monkeypatch, tmp_path):
    descriptor = os.environ.get(_CHILD_FD)
    if descriptor is not None:
        _child_case(mode, request, monkeypatch, int(descriptor))
        return

    prior = _dispositions()
    with ThreadPoolExecutor(max_workers=1) as pool:
        with _owned_child(request.node.nodeid, tmp_path) as (child, channel, stream):
            ready = _receive(stream, "ready")
            assert ready["pid"] == child.pid and child.poll() is None
            client = RerankLocalClient(
                ready["root"], expected_model_fingerprint=ready["model"],
                expected_tokenizer_fingerprint=ready["tokenizer"],
            )
            try:
                assert client.readiness() == RerankReadiness(
                    "warmed", ready["model"], ready["tokenizer"],
                )
                first = RerankWireRequest(
                    "synthetic-first", ready["model"], ready["tokenizer"], 8.0,
                    (RerankWirePair("pair-a", "hello", "café 世界"),),
                )
                _assert_scored(client.rerank(first), first)
                if mode == "active":
                    active = replace(first, request_id=_ACTIVE_REQUEST)
                    reply = pool.submit(client.rerank, active)
                    _receive(stream, "admitted")
                else:
                    _receive(stream, "idle")

                assert child.poll() is None
                child.send_signal(signal.SIGTERM)
                _send(channel, "signalled")

                if mode == "active":
                    _receive(stream, "drained")
                    assert not reply.done()
                    assert client.readiness() == RerankReadiness(
                        "running", ready["model"], ready["tokenizer"],
                    )
                    with pytest.raises(RerankTransportRefusal, match="^worker closed$"):
                        client.rerank(replace(first, request_id="synthetic-after-drain"))
                    assert not reply.done()
                    _send(channel, "late-refused")
                    _assert_scored(reply.result(timeout=_TURN_TIMEOUT), active)
                    assert client.live_operations() == {}
                    _send(channel, "reply-received")

                _receive(stream, "settled")
                with pytest.raises(RerankTransportRefusal):
                    client.readiness()
                _receive(stream, "released")
            finally:
                client.close()
    assert all(current is old for current, old in zip(_dispositions(), prior))
