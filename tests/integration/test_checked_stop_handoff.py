"""Checked stop witnesses using an owned child and real loopback peers."""

from contextlib import ExitStack
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import (
    private_online_http_response_delivery as delivery,
    private_online_listener as listener_owner,
    private_online_serving_process as process,
    private_online_serving_stop as stop,
    private_online_serving_turn as turn,
)
from test_private_online_serving_process import _deps
from test_private_online_serving_stop import _HEALTH_HEAD, _HEALTH_WIRE, _SIGNALS

_OPERATION_SECONDS = 4.0


def _witness(phase, patches, clients, stop_requested):
    client = None
    listeners = []
    accepted = []
    waits = []
    identities = []
    connected = []
    delivered = []
    closes = []

    real_bootstrap = listener_owner.bootstrap_private_listener
    real_select = listener_owner.select.select
    real_accept = socket.socket.accept
    real_close = socket.socket.close
    real_uuid = turn.uuid.uuid4
    real_connect = turn.conn.serve_online_serving_connection
    real_deliver = delivery.deliver_staged_http_response

    def latch():
        assert not stop_requested()
        signal.raise_signal(signal.SIGTERM)
        assert stop_requested()

    def bootstrap(*args):
        listener = real_bootstrap(*args)
        listeners.append(listener)
        return listener

    def wait(readers, writers, errors, remaining):
        nonlocal client
        waits.extend(readers)
        assert readers == listeners and not stop_requested()
        if phase == "late":
            latch()
        # Queue the actual peer inside the accept wait, after the latch in
        # the late case. Half-close the empty request so a regression cannot
        # stall waiting for the client to send bytes.
        client = clients.enter_context(
            socket.create_connection(readers[0].getsockname(), timeout=remaining)
        )
        if phase == "admitted":
            client.sendall(_HEALTH_HEAD)
        client.shutdown(socket.SHUT_WR)
        return real_select(readers, writers, errors, remaining)

    def accept(listener):
        peer, address = real_accept(listener)
        assert listener is listeners[0]
        assert stop_requested() is (phase == "late")
        accepted.append(peer)
        return peer, address

    def close(stream):
        if stream in listeners or stream in accepted:
            closes.append(stream)
        return real_close(stream)

    def request_identity():
        identity = real_uuid()
        identities.append(identity.hex)
        return identity

    def connect(peer, **kwargs):
        connected.append((peer, kwargs["request_id"], kwargs["end"]))
        if phase == "admitted":
            # The handoff has assigned its identity and original operation end.
            latch()
        return real_connect(peer, **kwargs)

    def deliver(staged, peer, **kwargs):
        result = real_deliver(staged, peer, **kwargs)
        delivered.append((kwargs["end"], time.monotonic(), result))
        return result

    patches.setattr(listener_owner, "bootstrap_private_listener", bootstrap)
    patches.setattr(listener_owner, "select", SimpleNamespace(select=wait))
    patches.setattr(socket.socket, "accept", accept)
    patches.setattr(socket.socket, "close", close)
    patches.setattr(turn, "uuid", SimpleNamespace(uuid4=request_identity))
    patches.setattr(turn.conn, "serve_online_serving_connection", connect)
    patches.setattr(delivery, "deliver_staged_http_response", deliver)

    outcome = process.serve_private_serving_process(
        listener_owner.EXACT_LOOPBACK_HOST, 0, 4,
        accept_wait_seconds=4.0, operation_duration_seconds=_OPERATION_SECONDS,
        stop_requested=stop_requested, **_deps(),
    )
    assert stop_requested()
    assert (outcome.kind, outcome.reason) == (process.KIND_STOPPED, None)
    assert len(listeners) == len(accepted) == 1
    assert waits == listeners
    assert closes == [accepted[0], listeners[0]]
    assert all(stream.fileno() == -1 for stream in closes)
    if phase == "late":
        assert (len(identities), len(connected)) == (0, 0), (
            "a peer accepted after the stop latch must receive neither a request "
            "identity nor connected handling"
        )
        assert delivered == []
        assert client.recv(1) == b""
    else:
        identity, = identities
        (peer, request_id, operation_end), = connected
        assert peer is accepted[0] and request_id == identity
        (delivery_end, completed, result), = delivered
        assert delivery_end is operation_end and completed < operation_end
        assert type(result) is delivery.HTTPResponseDeliveryComplete
        with client.makefile("rb") as response:
            assert response.read(len(_HEALTH_WIRE) + 1) == _HEALTH_WIRE


def _child(phase):
    signal.signal(signal.SIGINT, signal.default_int_handler)
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    prior = tuple(signal.getsignal(signum) for signum in _SIGNALS)
    try:
        with ExitStack() as clients, pytest.MonkeyPatch.context() as patches:
            with stop.serving_stop_scope() as stop_requested:
                assert stop_requested() is False
                _witness(phase, patches, clients, stop_requested)
    finally:
        assert all(signal.getsignal(sig) is old for sig, old in zip(_SIGNALS, prior))


@pytest.mark.parametrize("phase", ["admitted", "late"])
def test_checked_stop_handoff(phase):
    test_path = Path(__file__).resolve()
    repo = test_path.parents[2]
    result = subprocess.run(
        [sys.executable, "-B", str(test_path), phase],
        env={
            "LANG": "C.UTF-8",
            "OPENBLAS_NUM_THREADS": "1",
            "PYTHONPATH": os.pathsep.join(
                str(path) for path in (repo / "src", repo / "tests" / "unit", test_path.parent)
            ),
        },
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=12, check=False,
    )
    assert result.returncode == 0, result.stderr


if __name__ == "__main__":
    _child(sys.argv[1])
