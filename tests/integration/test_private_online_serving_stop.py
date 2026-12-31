"""The cooperative stop owner observed through real private synthetic serving."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import runpy
import signal
import socket
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import (
    config,
    private_online_http_envelope as envelope,
    private_online_http_response_delivery as delivery,
    private_online_listener as listener_owner,
    private_online_serving_entry as configured_entry,
    private_online_serving_input as input_owner,
    private_online_serving_process as process_owner,
    private_online_serving_slots as serving_slots,
    private_online_serving_stop as stop_owner,
)


_ACCEPT_SECONDS = 1.0
_OPERATION_SECONDS = 4.0
_CHILD_TIMEOUT = 8.0
_SIGNALS = (signal.SIGINT, signal.SIGTERM)
_TEST_PATH = Path(__file__).resolve()
_HEALTH_HEAD = b"GET /healthz HTTP/1.1\r\nHost: synthetic-014\r\n\r\n"
_HEALTH_WIRE = (
    b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 5\r\n"
    b"Connection: close\r\n\r\nalive"
)


def _send(channel, event, **fields):
    channel.sendall(json.dumps({"event": event, **fields}).encode("ascii") + b"\n")


def _receive(stream, event):
    raw = stream.readline(4096)
    assert raw and raw.endswith(b"\n")
    message = json.loads(raw)
    assert message.pop("event") == event, message
    return message


class _ServingWitness:
    """The child observes real owner calls without changing serving dependencies."""

    def __init__(self, channel, stream, mode):
        self.channel = channel
        self.stream = stream
        self.mode = mode
        self.callback = None
        self.binds = []
        self.waits = []
        self.accepts = []
        self.closes = []
        self.operation_end = None
        self.request_id = None
        self.delivered = False
        self.loads = []

    def observe(self, patches):
        real_load = config.load_config
        real_bootstrap = listener_owner.bootstrap_private_listener
        real_select = listener_owner.select.select
        real_accept = listener_owner.accept_private_peer
        real_input = input_owner.read_online_serving_input
        real_deliver = delivery.deliver_staged_http_response
        real_close = process_owner._close_listener_once
        real_process = process_owner.serve_private_serving_process

        def load(path):
            self.loads.append(path)
            return real_load(path)

        def process(*args, **kwargs):
            assert kwargs["stop_requested"] is self.callback
            assert kwargs["accept_wait_seconds"] == _ACCEPT_SECONDS
            assert kwargs["operation_duration_seconds"] == _OPERATION_SECONDS
            return real_process(*args, **kwargs)

        def bootstrap(*args):
            listener = real_bootstrap(*args)
            self.binds.append(listener)
            _send(self.channel, "listening", address=listener.getsockname())
            return listener

        def wait(readers, writers, errors, remaining):
            listener, = readers
            assert listener is self.binds[0] and listener.gettimeout() == 0.0
            assert not self.callback()
            assert 0.0 < remaining <= _ACCEPT_SECONDS
            started = time.monotonic()
            self.waits.append(started)
            _send(self.channel, "wait-open", started=started, remaining=remaining)
            ready, writes, exceptional = real_select(readers, writers, errors, remaining)
            if self.mode == "idle":
                assert self.callback()
                _send(self.channel, "wait-finished", observed=time.monotonic(), ready=bool(ready))
            return ready, writes, exceptional

        def accept(listener, end):
            result = real_accept(listener, end)
            self.accepts.append(result.outcome)
            return result

        def read_input(stream, **kwargs):
            handoff = real_input(stream, **kwargs)
            assert self.mode == "accepted"
            assert handoff.envelope.route is envelope.HTTPRouteKind.HEALTH
            assert not self.callback()
            end = kwargs["end"]
            request_id = kwargs["request_id"]
            self.operation_end = end
            self.request_id = request_id
            assert handoff.end is end
            started = time.monotonic()
            assert 0 < end - started <= _OPERATION_SECONDS
            _send(self.channel, "accepted", end=end, observed=started, request_id=request_id)
            _receive(self.stream, "continue")
            assert self.callback() and time.monotonic() < end
            return handoff

        def deliver(staged, stream, **kwargs):
            assert self.callback()
            assert kwargs["end"] is self.operation_end
            result = real_deliver(staged, stream, **kwargs)
            assert type(result) is delivery.HTTPResponseDeliveryComplete
            finished = time.monotonic()
            assert finished < self.operation_end
            self.delivered = True
            _send(self.channel, "delivered", end=kwargs["end"], observed=finished,
                  request_id=self.request_id)
            return result

        def close(listener, primary):
            assert listener is self.binds[0] and listener.fileno() >= 0
            assert self.callback() and primary is None
            self.closes.append(listener)
            result = real_close(listener, primary)
            assert listener.fileno() == -1
            return result

        patches.setattr(config, "load_config", load)
        patches.setattr(process_owner, "serve_private_serving_process", process)
        patches.setattr(listener_owner, "bootstrap_private_listener", bootstrap)
        patches.setattr(listener_owner, "select", SimpleNamespace(select=wait))
        patches.setattr(listener_owner, "accept_private_peer", accept)
        patches.setattr(input_owner, "read_online_serving_input", read_input)
        patches.setattr(delivery, "deliver_staged_http_response", deliver)
        patches.setattr(process_owner, "_close_listener_once", close)


def _serve_health_fixture(config_path, callback):
    return configured_entry.serve_private_serving_entry(
        config_path, stop_requested=callback, head_bound_bytes=8192,
        read_bound_bytes=1024, body_ceiling_bytes=4096, body_cap_bytes=1024,
        send_chunk_bytes=65536, max_result_count=2, supported_retrieval_modes=frozenset({"hybrid"}),
        supported_response_languages=frozenset({"en"}),
        slots=serving_slots.ServingOperationSlots(2, 1),
        originals=None, derived=None, store_root=None, encoder=None, composition=None,
        expected_snapshot_id=None, expected_generation=None, owners=None, grants=None,
        restrictions=None, template_id=None, policy=None, policy_observation=None,
        default_result_count=2, count=2, budget=1, count_sequence=(), generator=None,
        output_reserve=1, deadline_seconds=1.0, support_plan=None, annotation_owner=None,
        address_owner=None, byte_ceiling=4096, revision_bindings={}, reader=None,
    )


def _child(mode, descriptor, config_path):
    def previous_int(_signum, _frame):
        raise AssertionError("the prior child disposition was reached during the stop scope")

    signal.signal(signal.SIGINT, previous_int)
    prior_term = signal.SIG_IGN if mode == "before-wait" else signal.SIG_DFL
    signal.signal(signal.SIGTERM, prior_term)
    prior = tuple(signal.getsignal(signum) for signum in _SIGNALS)
    with socket.socket(fileno=descriptor) as channel:
        channel.settimeout(_CHILD_TIMEOUT)
        with channel.makefile("rb") as stream, pytest.MonkeyPatch.context() as patches:
            witness = _ServingWitness(channel, stream, mode)
            witness.observe(patches)
            with stop_owner.serving_stop_scope() as callback:
                witness.callback = callback
                installed = tuple(signal.getsignal(signum) for signum in _SIGNALS)
                assert callable(installed[0]) and installed[0] is installed[1]
                assert all(current is not old for current, old in zip(installed, prior))
                assert callback() is False
                _send(channel, "armed")
                if mode == "before-wait":
                    _receive(stream, "continue")
                    assert callback() is True
                outcome = _serve_health_fixture(config_path, callback)
                assert callback() is True
                assert (outcome.kind, outcome.reason) == (process_owner.KIND_STOPPED, None)
                assert witness.loads == [config_path]
                assert len(witness.binds) == len(witness.closes) == 1
                assert len(witness.waits) == (0 if mode == "before-wait" else 1)
                expected_accepts = {
                    "idle": [listener_owner.PEER_ACCEPT_TIMEOUT],
                    "accepted": [listener_owner.PEER_ACCEPTED],
                    "before-wait": [],
                }
                assert witness.accepts == expected_accepts[mode]
                assert witness.delivered is (mode == "accepted")
            restored = tuple(signal.getsignal(signum) for signum in _SIGNALS)
            assert all(current is old for current, old in zip(restored, prior))
            if mode == "before-wait":
                with stop_owner.serving_stop_scope() as fresh:
                    assert fresh is not callback and fresh() is False
                    signal.raise_signal(signal.SIGTERM)
                    assert fresh() is True
                assert all(signal.getsignal(signum) is old for signum, old in zip(_SIGNALS, prior))
            _send(channel, "stopped", waits=len(witness.waits), accepts=len(witness.accepts),
                  closes=len(witness.closes))


@contextmanager
def _owned_child(tmp_path, mode):
    payload = {
        "schema_version": 1,
        "generator": {
            "route": {"base_url": "http://gateway.invalid/v1", "model": "synthetic-stop-model",
                      "api": "v1-responses", "timeout_seconds": 60},
            "context_expected_tokens": 32768, "output_reserve_tokens": 1536,
            "deadline_seconds": 120, "max_inflight": 1,
        },
        "direct_generation": {"enabled": False},
        "serving_listener": {"host": listener_owner.EXACT_LOOPBACK_HOST, "port": 0, "backlog": 64},
        "serving_process": {"accept_wait_seconds": _ACCEPT_SECONDS,
                            "operation_duration_seconds": _OPERATION_SECONDS},
    }
    config_path = tmp_path / "stop-entry.json"
    config_path.write_text(json.dumps(payload), encoding="utf-8")
    repo = _TEST_PATH.parents[2]
    import_paths = (repo / "src", repo / "tests" / "unit", repo / "tests" / "integration")
    environment = {
        "LANG": "C.UTF-8",
        "OPENBLAS_NUM_THREADS": "1",
        "PYTHONPATH": os.pathsep.join(str(path) for path in import_paths),
    }
    parent, child = socket.socketpair()
    with parent, child:
        parent.settimeout(_CHILD_TIMEOUT)
        with (tmp_path / "child-errors.log").open("w+b") as errors:
            command = [sys.executable, "-B", str(_TEST_PATH), mode,
                       str(child.fileno()), str(config_path)]
            process = subprocess.Popen(
                command, pass_fds=(child.fileno(),), stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=errors, env=environment,
            )
            child.close()
            try:
                with parent.makefile("rb") as stream:
                    yield process, parent, stream
                assert process.wait(timeout=_CHILD_TIMEOUT) == 0
            except Exception:
                errors.seek(0)
                diagnostics = errors.read(8192).decode("utf-8", errors="replace")
                if diagnostics:
                    pytest.fail(diagnostics)
                raise
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=_CHILD_TIMEOUT)


def _signal_ready_child(process, signum):
    assert process.poll() is None
    sent = time.monotonic()
    process.send_signal(signum)
    return sent


@pytest.mark.parametrize("signum", _SIGNALS)
def test_owned_idle_wait_observes_ready_child_stop_after_one_real_wait(tmp_path, signum):
    with _owned_child(tmp_path, "idle") as (process, _channel, stream):
        _receive(stream, "armed")
        _receive(stream, "listening")
        began = _receive(stream, "wait-open")
        sent = _signal_ready_child(process, signum)
        completed = _receive(stream, "wait-finished")
        assert completed["ready"] is False
        assert began["started"] <= sent < completed["observed"]
        assert completed["observed"] >= began["started"] + began["remaining"] - 0.015
        assert _receive(stream, "stopped") == {"waits": 1, "accepts": 1, "closes": 1}


@pytest.mark.parametrize("signum", _SIGNALS)
def test_owned_accepted_turn_keeps_its_response_and_deadline(tmp_path, signum):
    with _owned_child(tmp_path, "accepted") as (process, channel, stream):
        _receive(stream, "armed")
        listening = _receive(stream, "listening")
        _receive(stream, "wait-open")
        with socket.create_connection(tuple(listening["address"]), timeout=_CHILD_TIMEOUT) as peer:
            peer.sendall(_HEALTH_HEAD)
            accepted = _receive(stream, "accepted")
            sent = _signal_ready_child(process, signum)
            _send(channel, "continue")
            delivered = _receive(stream, "delivered")
            assert accepted["observed"] <= sent < delivered["observed"] < accepted["end"]
            assert delivered["end"] == accepted["end"]
            assert delivered["request_id"] == accepted["request_id"]
            with peer.makefile("rb") as response:
                assert response.read(len(_HEALTH_WIRE) + 1) == _HEALTH_WIRE
        assert _receive(stream, "stopped") == {"waits": 1, "accepts": 1, "closes": 1}


def test_owned_process_latched_before_first_wait_and_fresh_scope(tmp_path):
    with _owned_child(tmp_path, "before-wait") as (process, channel, stream):
        _receive(stream, "armed")
        _signal_ready_child(process, signal.SIGINT)
        _send(channel, "continue")
        _receive(stream, "listening")
        assert _receive(stream, "stopped") == {"waits": 0, "accepts": 0, "closes": 1}


class _Interruption(BaseException):
    pass


class _SignalTable:
    """Synthetic dispositions and bounded registration fault controls."""

    SIG_DFL = signal.SIG_DFL
    SIG_IGN = signal.SIG_IGN

    def __init__(self):
        def previous(_signum, _frame):
            pass

        self.prior = {signal.SIGINT: previous, signal.SIGTERM: signal.SIG_IGN}
        self.current = self.prior.copy()
        self.registrations = []
        self.observations = []
        self.faults = {}

    def getsignal(self, signum):
        self.observations.append(signum)
        return self.current[signum]

    def signal(self, signum, handler):
        phase = "restore" if handler is self.prior[signum] else "install"
        self.registrations.append((phase, signum))
        previous = self.current[signum]
        fault, changed = self.faults.get((phase, signum), (None, True))
        if changed:
            self.current[signum] = handler
        if fault is not None:
            raise fault
        return previous

    def assert_restored(self):
        assert all(self.current[signum] is prior for signum, prior in self.prior.items())


def test_module_import_leaves_signal_dispositions_unobserved(monkeypatch):
    platform = _SignalTable()
    monkeypatch.setattr(signal, "signal", platform.signal)
    monkeypatch.setattr(signal, "getsignal", platform.getsignal)
    runpy.run_path(stop_owner.__file__)
    assert not platform.observations and not platform.registrations
    platform.assert_restored()


def test_foreign_thread_entry_refuses_before_reading_any_disposition(monkeypatch):
    platform = _SignalTable()
    monkeypatch.setattr(stop_owner, "signal", platform)
    outcomes = []

    def run():
        try:
            with stop_owner.serving_stop_scope():
                outcomes.append(None)
        except BaseException as error:
            outcomes.append(error)

    worker = threading.Thread(target=run)
    worker.start()
    worker.join(timeout=2)
    assert not worker.is_alive()
    failure, = outcomes
    assert type(failure) is stop_owner.ServingStopError
    assert not platform.observations and not platform.registrations


def test_unrestorable_prior_disposition_refuses_before_install(monkeypatch):
    platform = _SignalTable()
    platform.current[signal.SIGTERM] = None
    monkeypatch.setattr(stop_owner, "signal", platform)
    with pytest.raises(stop_owner.ServingStopError, match="^serving stop scope refused$"):
        with stop_owner.serving_stop_scope():
            pytest.fail("the unrestorable prior case yielded a callback")
    assert platform.observations == list(_SIGNALS)
    assert not platform.registrations


@pytest.mark.parametrize("case", ("ordinary-before", "interrupt-before", "interrupt-after"))
def test_partial_registration_restores_every_changed_disposition(monkeypatch, case):
    platform = _SignalTable()
    monkeypatch.setattr(stop_owner, "signal", platform)
    ordinary = case == "ordinary-before"
    failure = OSError("bounded registration fault") if ordinary else _Interruption("setup")
    changed = case == "interrupt-after"
    platform.faults["install", signal.SIGTERM] = (failure, changed)
    expected_type = stop_owner.ServingStopError if ordinary else _Interruption
    with pytest.raises(expected_type) as caught:
        with stop_owner.serving_stop_scope():
            pytest.fail("the partial registration case yielded a callback")
    if ordinary:
        assert caught.value.__context__ is None and caught.value.__cause__ is None
        assert str(caught.value) == "serving stop scope refused"
    else:
        assert caught.value is failure
    restorations = [("restore", signal.SIGINT)]
    if changed:
        restorations.insert(0, ("restore", signal.SIGTERM))
    assert platform.registrations == [("install", signum) for signum in _SIGNALS] + restorations
    platform.assert_restored()


@pytest.mark.parametrize(("case", "expected"), (
    ("ordinary-cleanup", "bounded"),
    ("caller-ordinary", "caller"),
    ("caller-ordinary-alone", "caller"),
    ("caller-interruption", "caller"),
    ("first-cleanup-interruption", "cleanup"),
    ("later-cleanup-interruption", "later"),
))
def test_cleanup_attempt_order_and_first_nonordinary_identity(monkeypatch, case, expected):
    platform = _SignalTable()
    monkeypatch.setattr(stop_owner, "signal", platform)
    caller_fault = (
        _Interruption("caller") if case == "caller-interruption" else ValueError("caller")
    )
    cleanup_fault = (
        _Interruption("first cleanup")
        if case in ("caller-interruption", "first-cleanup-interruption")
        else OSError("ordinary cleanup")
    )
    later_fault = _Interruption("later cleanup")
    if case != "caller-ordinary-alone":
        platform.faults["restore", signal.SIGTERM] = (cleanup_fault, True)
    if case in ("first-cleanup-interruption", "later-cleanup-interruption"):
        platform.faults["restore", signal.SIGINT] = (later_fault, True)

    with pytest.raises(BaseException) as caught:
        with stop_owner.serving_stop_scope() as stop:
            assert stop() is False
            if case in (
                "caller-ordinary", "caller-ordinary-alone", "caller-interruption",
                "later-cleanup-interruption",
            ):
                raise caller_fault
    if expected == "bounded":
        assert type(caught.value) is stop_owner.ServingStopError
        assert caught.value.__context__ is None
        assert str(caught.value) == "serving stop scope refused"
    else:
        assert caught.value is {
            "caller": caller_fault, "cleanup": cleanup_fault, "later": later_fault,
        }[expected]
    assert platform.registrations == [("install", signal.SIGINT), ("install", signal.SIGTERM),
                                      ("restore", signal.SIGTERM), ("restore", signal.SIGINT)]
    platform.assert_restored()


if __name__ == "__main__":
    _child(sys.argv[1], int(sys.argv[2]), sys.argv[3])
