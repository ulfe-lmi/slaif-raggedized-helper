"""Bounded staged HTTP response delivery witnesses (objective 014,
PAR-014-SERVING-HTTP-RESPONSE-DELIVERY-A).

Offline and fully synthetic: every stream, staged response, send
size and end is generated here on one locally owned connected
socket pair (a UNIX socketpair) under one exact caller-owned
monotonic end; no listener, header parse, dispatch, connection,
policy, model or service is touched, and the module under test
takes no destination and creates no connection.  Witnesses the
exact complete head-then-payload order on the wire with the
complete body bytes preserved, the finite nonblocking
partial-write accounting by actual accepted count, the configured
send size bounding every finite transfer, the no retry of an
already accepted prefix after partial delivery and after a
timeout, the readiness race as one fixed incomplete outcome with
no second transfer, the completion observed after the original
end withholding the complete outcome, the expiry before any
transfer, the existing socket state after an ordinary transport
fault and after a non-Exception interruption propagating by
identity, the timeout state restored once when changed, the
pre-first-write refusals keeping the nominated stream exactly as
observed, and the no secret-bearing outward representation with
no staged fragment retained in the outward frame.  Timer
injection is scoped to owned test observations with zero
dependence on deployed sockets.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import dataclasses
import inspect
import select
import socket
import sys
import threading
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_http_response_delivery as hrd
from slaif_raggedized_helper import private_online_operation_admission as pooa

DEADLINE = pooa._DEADLINE_EXPIRED
CHUNK = 65536
CANARY = b"canary-response-delivery-" + b"m" * 16
_UNSET = object()

# The standard HTTP/1.1 reason phrases the exact head bytes must
# carry, witnessed independently of the module's own table.
_PHRASES = {
    200: "OK",
    429: "Too Many Requests",
    503: "Service Unavailable",
}


def _pair():
    owner, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    return owner, peer


def _end(later=5.0):
    return time.monotonic() + later


def _exact_head(status, kind, length):
    return (f"HTTP/1.1 {status} {_PHRASES[status]}\r\n"
            f"Content-Type: {kind}\r\n"
            f"Content-Length: {length}\r\n"
            f"Connection: close\r\n"
            f"\r\n").encode("utf-8")


def _staged(status=200, body=None):
    # The genuine reviewed response stage: the exact private staged
    # output the delivery owner re-admits.
    if body is None:
        body = b'{"answer":"ok"}'
    value = hpr.stage_http_response(
        status, hpr.CONTENT_JSON, body,
        end=_end(), body_cap_bytes=65536)
    assert type(value) is hpr.HTTPResponseStaged
    return value


def _deliver(staged, stream, end=_UNSET, chunk=CHUNK):
    return hrd.deliver_staged_http_response(
        staged, stream,
        end=_end() if end is _UNSET else end,
        send_chunk_bytes=chunk)


def _complete(value):
    assert type(value) is hrd.HTTPResponseDeliveryComplete
    assert value.kind == hrd.KIND_COMPLETE
    assert not hasattr(value, "reason")
    assert not hasattr(value, "boundary")
    return value


def _incomplete(value, reason, boundary):
    assert type(value) is hrd.HTTPResponseDeliveryIncomplete
    assert value.kind == hrd.KIND_INCOMPLETE
    assert value.reason == reason
    assert value.boundary is boundary
    return value


def _refused(value, reason):
    assert type(value) is hrd.HTTPResponseDeliveryRefused
    assert value.kind == hrd.KIND_REFUSED
    assert value.reason == reason
    assert not hasattr(value, "boundary")
    return value


def _drain(peer, want):
    data = b""
    while len(data) < want:
        part = peer.recv(want - len(data))
        if not part:
            break
        data += part
    return data


def _pending(stream):
    ready, _, _ = select.select([stream], [], [], 0)
    return bool(ready)


def _peer_run(fn):
    def _run():
        try:
            fn()
        except OSError:
            pass

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    return thread


# -- fixed vocabulary and outcome shape --------------------------------------


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/integration/... -> worktree root / src), so a canonical
    # transfer or CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (hrd, hpr, pooa):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_api_surface():
    assert hrd.KIND_COMPLETE == "COMPLETE"
    assert hrd.KIND_INCOMPLETE == "INCOMPLETE"
    assert hrd.KIND_REFUSED == "REFUSED"
    assert ([field.name
             for field in dataclasses.fields(hrd.HTTPResponseDeliveryComplete)
             ] == ["kind"]
            and [field.name
                 for field in dataclasses.fields(
                     hrd.HTTPResponseDeliveryIncomplete)]
            == ["kind", "reason", "boundary"]
            and [field.name
                 for field in dataclasses.fields(
                     hrd.HTTPResponseDeliveryRefused)]
            == ["kind", "reason"])
    assert hrd.DELIVERY_REFUSAL_REASONS == (
        hrd.REASON_STAGED, hrd.REASON_STREAM, hrd.REASON_CHUNK,
        hrd.REASON_END, DEADLINE)
    assert hrd.DELIVERY_INCOMPLETE_REASONS == (
        hrd.REASON_SEND_REFUSED, hrd.REASON_SEND_FAULTED, DEADLINE)
    # The closed cause vocabulary: a foreign cause is refused by the
    # constructors themselves.
    for make in (
        lambda: hrd.HTTPResponseDeliveryComplete("other"),
        lambda: hrd.HTTPResponseDeliveryIncomplete(hrd.KIND_INCOMPLETE,
                                                   "other", True),
        lambda: hrd.HTTPResponseDeliveryIncomplete(hrd.KIND_INCOMPLETE,
                                                   DEADLINE, 1),
        lambda: hrd.HTTPResponseDeliveryRefused(hrd.KIND_REFUSED, "other"),
        lambda: hrd.HTTPResponseDeliveryRefused("other",
                                                hrd.REASON_STAGED),
    ):
        with pytest.raises(ValueError):
            make()
    for value in (
        hrd.HTTPResponseDeliveryComplete(hrd.KIND_COMPLETE),
        hrd.HTTPResponseDeliveryIncomplete(hrd.KIND_INCOMPLETE, DEADLINE,
                                           True),
        hrd.HTTPResponseDeliveryRefused(hrd.KIND_REFUSED, "staged"),
    ):
        with pytest.raises(dataclasses.FrozenInstanceError):
            value.kind = "other"
        assert not hasattr(value, "__dict__")
    parameters = list(inspect.signature(hrd.deliver_staged_http_response)
                      .parameters)
    assert parameters == ["staged", "stream", "end", "send_chunk_bytes"]
    for name in ("end", "send_chunk_bytes"):
        assert (inspect.signature(hrd.deliver_staged_http_response)
                .parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)


# -- exact complete head then payload -----------------------------------------


def test_exact_complete_head_then_payload_on_the_wire():
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = '{"answer":"Kako podaljšam rezervacijo? žšč č"}'.encode("utf-8")
    assert len(body) > len(body.decode("utf-8"))
    staged = _staged(200, body)
    total = len(staged.head) + len(staged.body)
    got = []

    def _read():
        got.append(_drain(peer, total))

    thread = _peer_run(_read)
    _complete(_deliver(staged, owner))
    thread.join(timeout=5.0)
    # The exact submitted byte order on the wire: the exact head
    # bytes first, then the complete body bytes, byte for byte.
    assert got == [staged.head + staged.body]
    assert got[0][:len(staged.head)] == staged.head
    assert got[0][len(staged.head):] == body
    assert staged.head == _exact_head(200, hpr.CONTENT_JSON, len(body))
    # The owner's existing timeout state is restored once.
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_finite_nonblocking_partial_write_accounting(monkeypatch):
    # A short send advances by its actual accepted count: the
    # scripted partial accepts account exactly, the wire order stays
    # exact, and the transfer runs in the actual nonblocking state
    # with the owner timeout restored once when changed.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"p" * 16)
    total = len(staged.head) + len(staged.body)
    original_send = socket.socket.send
    original_settimeout = socket.socket.settimeout
    timeouts = []
    transfers = []
    accepts = [3, 5, 2]  # scripted actual accepted counts

    def _partial(self, data, *args, **kwargs):
        if self is owner:
            transfers.append((self.getblocking(), self.gettimeout()))
            if accepts:
                count = min(accepts.pop(0), len(data))
                # The scripted short accept: only the accepted
                # prefix crosses the wire; the remainder stays for
                # the next transfer and is never restarted.
                return original_send(self, data[:count])
            return original_send(self, data)
        return original_send(self, data, *args, **kwargs)

    def _spy_timeout(self, value):
        if self is owner:
            timeouts.append(value)
        return original_settimeout(self, value)

    monkeypatch.setattr(socket.socket, "send", _partial)
    monkeypatch.setattr(socket.socket, "settimeout", _spy_timeout)
    got = []

    def _read():
        got.append(_drain(peer, total))

    thread = _peer_run(_read)
    _complete(_deliver(staged, owner))
    thread.join(timeout=5.0)
    assert got == [staged.head + staged.body]
    # Every transfer ran in the actual nonblocking state: the None
    # state is blocking mode, so the spy observes the real socket
    # state at the transfer.
    assert transfers and all(state == (False, 0.0)
                             for state in transfers)
    # One owned nonblocking setup, then the owner-state restore
    # once: no relative write timer is ever programmed.
    assert timeouts == [0.0, 1.25]
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_configured_send_size_bounds_every_finite_transfer(monkeypatch):
    # Each finite transfer copies at most one bounded chunk under
    # the configured send size, and the staged-size response still
    # arrives exact on the wire.
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"q" * 5000
    staged = _staged(200, body)
    total = len(staged.head) + len(staged.body)
    original_send = socket.socket.send
    sizes = []

    def _count(self, data, *args, **kwargs):
        if self is owner:
            sizes.append(len(data))
        return original_send(self, data, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "send", _count)
    got = []

    def _read():
        got.append(_drain(peer, total))

    thread = _peer_run(_read)
    _complete(_deliver(staged, owner, chunk=1024))
    thread.join(timeout=5.0)
    assert got == [staged.head + staged.body]
    assert sizes and all(size <= 1024 for size in sizes)
    assert sum(sizes) == total
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


# -- no restart of an accepted prefix ------------------------------------------


def test_no_retry_of_accepted_prefix_after_partial_delivery(monkeypatch):
    # After the first accepted prefix, one transport fault is the
    # one finite incomplete outcome: no retry of the accepted
    # prefix, no second outcome, and no byte beyond the prefix
    # crosses the wire.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"r" * 16)
    total = len(staged.head) + len(staged.body)
    original_send = socket.socket.send
    calls = []

    def _fault_after_prefix(self, data, *args, **kwargs):
        if self is owner:
            calls.append(len(data))
            if len(calls) == 1:
                # Accept exactly the first eight bytes on the wire.
                return original_send(self, data[:8])
            raise OSError("synthetic transport fault")
        return original_send(self, data, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "send", _fault_after_prefix)
    _incomplete(_deliver(staged, owner), hrd.REASON_SEND_FAULTED, True)
    # One accepted prefix and one failed transfer only: the exact
    # suffix is never restarted from the beginning.
    assert calls == [total, total - 8]
    assert peer.recv(8) == (staged.head + staged.body)[:8]
    peer.settimeout(0.0)
    with pytest.raises(BlockingIOError):
        peer.recv(16)
    peer.settimeout(None)
    # The first accepted byte began the irrevocable wire delivery
    # boundary, and the owner's state was restored once.
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_timeout_after_partial_delivery_does_not_restart_the_prefix(
        monkeypatch,
):
    # The original end crossing after an accepted prefix: the exact
    # suffix is never restarted, no second transfer follows the
    # timeout, and the incomplete outcome keeps the boundary flag.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"t" * 16)
    total = len(staged.head) + len(staged.body)
    original_send = socket.socket.send
    calls = []

    def _partial_once(self, data, *args, **kwargs):
        if self is owner:
            calls.append(len(data))
            return original_send(self, data[:4])
        return original_send(self, data, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "send", _partial_once)
    real = time.monotonic
    base = real()
    end = base + 0.5
    remaining = [base] * 6 + [end + 1.0]

    def _clock():
        return remaining.pop(0)

    monkeypatch.setattr(time, "monotonic", _clock)
    _incomplete(_deliver(staged, owner, end=end), DEADLINE, True)
    assert remaining == []  # exactly the scripted observations
    # One transfer only: the accepted prefix is never restarted.
    assert calls == [total]
    assert peer.recv(4) == (staged.head + staged.body)[:4]
    peer.settimeout(0.0)
    with pytest.raises(BlockingIOError):
        peer.recv(16)
    peer.settimeout(None)
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_readiness_race_is_one_incomplete_without_second_transfer(
        monkeypatch,
):
    # A readiness race: the nonblocking transfer faults even though
    # readiness reported: that failed transfer is the one finite
    # incomplete outcome with no second transfer and no wire byte.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"u" * 8)
    original_send = socket.socket.send
    calls = []

    def _race(self, data, *args, **kwargs):
        if self is owner:
            calls.append(len(data))
            raise BlockingIOError("synthetic readiness race")
        return original_send(self, data, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "send", _race)
    _incomplete(_deliver(staged, owner), hrd.REASON_SEND_REFUSED, False)
    # One failed transfer only, no byte crossed, state restored.
    assert len(calls) == 1
    assert not _pending(peer)
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


# -- completion against the original end ---------------------------------------


def test_completion_observed_after_the_original_end_withholds_complete(
        monkeypatch,
):
    # Every staged byte is accepted and the timeout state is
    # restored; the one final clock observation after the restore
    # and immediately before release crossing the same original end
    # withholds the complete outcome.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"v" * 8)
    total = len(staged.head) + len(staged.body)
    real = time.monotonic
    base = real()
    end = base + 0.5
    # Exactly seven clock observations: the two end admissions,
    # the post-setup check, the wait computation, the post-wait
    # check, the post-transfer check and the one final
    # observation, which crosses the same original end.
    remaining = [base, base, base, base, base, base, end + 1.0]

    def _clock():
        return remaining.pop(0)

    monkeypatch.setattr(time, "monotonic", _clock)
    got = []

    def _read():
        got.append(_drain(peer, total))

    thread = _peer_run(_read)
    _incomplete(_deliver(staged, owner, end=end), DEADLINE, True)
    thread.join(timeout=5.0)
    assert remaining == []
    assert got == [staged.head + staged.body]  # every byte accepted
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_complete_value_constructed_before_the_final_clock_observation(
        monkeypatch,
):
    # Every staged byte is accepted and the restore is armed; the
    # prospective complete value is constructed before the one
    # final clock observation, so the final observation is the
    # last act before the outward release of the complete outcome.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"z" * 8)
    total = len(staged.head) + len(staged.body)
    original_complete = hrd.HTTPResponseDeliveryComplete
    original_settimeout = socket.socket.settimeout
    real = time.monotonic
    base = real()
    end = base + 0.5
    # Exactly seven clock observations: the two end admissions,
    # the post-setup check, the wait computation, the post-wait
    # check, the post-transfer check and the one final
    # observation, which stays within the same original end.
    remaining = [base, base, base, base, base, base, base + 0.4]
    events = []

    def _clock():
        events.append("observe")
        return remaining.pop(0)

    def _recording_complete(kind):
        events.append("construct")
        return original_complete(kind)

    def _spy_timeout(self, value):
        if self is owner:
            events.append(("settimeout", value))
        return original_settimeout(self, value)

    monkeypatch.setattr(time, "monotonic", _clock)
    monkeypatch.setattr(hrd, "HTTPResponseDeliveryComplete",
                        _recording_complete)
    monkeypatch.setattr(socket.socket, "settimeout", _spy_timeout)
    got = []

    def _read():
        got.append(_drain(peer, total))

    thread = _peer_run(_read)
    value = _deliver(staged, owner, end=end)
    thread.join(timeout=5.0)
    assert remaining == []  # exactly the scripted observations
    # The construction precedes the one final observation, which is
    # the last act before the outward release.
    assert events == [
        "observe", "observe", ("settimeout", 0.0),
        "observe", "observe", "observe", "observe",
        ("settimeout", 1.25), "construct", "observe",
    ]
    assert type(value) is original_complete
    assert value.kind == hrd.KIND_COMPLETE
    assert got == [staged.head + staged.body]
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_expiry_before_any_transfer_is_incomplete_without_wire_bytes(
        monkeypatch,
):
    # The original end crossing before any transfer: one finite
    # incomplete outcome with no wire byte, no transfer, and the
    # owned nonblocking state restored once when changed.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"w" * 8)
    original_send = socket.socket.send
    original_settimeout = socket.socket.settimeout
    timeouts = []
    sends = []

    def _spy_send(self, data, *args, **kwargs):
        sends.append(self)
        return original_send(self, data, *args, **kwargs)

    def _spy_timeout(self, value):
        if self is owner:
            timeouts.append(value)
        return original_settimeout(self, value)

    monkeypatch.setattr(socket.socket, "send", _spy_send)
    monkeypatch.setattr(socket.socket, "settimeout", _spy_timeout)
    real = time.monotonic
    base = real()
    end = base + 0.5
    # Exactly four clock observations: the two end admissions, the
    # post-setup check and the wait computation, which crosses the
    # same original end before any transfer.
    remaining = [base, base, base, end + 1.0]

    def _clock():
        return remaining.pop(0)

    monkeypatch.setattr(time, "monotonic", _clock)
    _incomplete(_deliver(staged, owner, end=end), DEADLINE, False)
    assert remaining == []
    assert sends == []  # no transfer was authorized
    assert not _pending(peer)  # no wire byte
    assert timeouts == [0.0, 1.25]  # changed, then restored once
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


# -- existing socket state after failure and interruption ----------------------


def test_ordinary_transport_fault_keeps_the_existing_socket_state(
        monkeypatch,
):
    # An ordinary transport fault before any byte: one finite
    # incomplete outcome, the existing socket state preserved for
    # the enclosing owner, and no closure performed here.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"x" * 8)
    original_send = socket.socket.send

    def _reset(self, data, *args, **kwargs):
        if self is owner:
            raise ConnectionResetError("synthetic peer reset")
        return original_send(self, data, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "send", _reset)
    _incomplete(_deliver(staged, owner), hrd.REASON_SEND_FAULTED, False)
    assert owner.gettimeout() == 1.25
    assert not _pending(peer)
    owner.close()
    peer.close()


def test_post_restore_fault_keeps_one_owned_restore_attempt(monkeypatch):
    # A synthetic fault after the restore of the owner state on the
    # success path: one owned restore attempt only, the fixed
    # incomplete outcome, the observed original state as the
    # attempt's target, every byte already accepted, and no second
    # attempt on any path.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"s" * 8)
    total = len(staged.head) + len(staged.body)
    original_settimeout = socket.socket.settimeout
    timeouts = []

    def _faulting_restore(self, value):
        if self is owner:
            timeouts.append(value)
            original_settimeout(self, value)
            if value != 0.0:
                raise OSError("synthetic post-restoration fault")
        return original_settimeout(self, value)

    monkeypatch.setattr(socket.socket, "settimeout", _faulting_restore)
    got = []

    def _read():
        got.append(_drain(peer, total))

    thread = _peer_run(_read)
    _incomplete(_deliver(staged, owner), hrd.REASON_SEND_FAULTED, True)
    thread.join(timeout=5.0)
    # One owned nonblocking setup and one owned restore attempt with
    # the observed original state as its target: no second attempt.
    assert timeouts == [0.0, 1.25]
    assert got == [staged.head + staged.body]  # every byte accepted
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_interruption_during_delivery_propagates_by_identity(monkeypatch):
    # A non-Exception interruption during the bounded delivery,
    # after an accepted prefix: it propagates by identity and the
    # owned original state is restored by the local cleanup.
    class _Interrupt(BaseException):
        pass

    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, b"y" * 8)
    boom = _Interrupt()
    state = {"boom": False}
    original_send = socket.socket.send

    def _interrupting_send(self, data, *args, **kwargs):
        if self is owner:
            if not state["boom"]:
                state["boom"] = True
                return original_send(self, data[:4])
            raise boom
        return original_send(self, data, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "send", _interrupting_send)
    with pytest.raises(BaseException) as exc:
        _deliver(staged, owner)
    assert exc.value is boom
    # The local cleanup restored the owned original state and the
    # accepted prefix stays exactly on the wire.
    assert owner.gettimeout() == 1.25
    assert peer.recv(4) == (staged.head + staged.body)[:4]
    owner.close()
    peer.close()


# -- pre-first-write refusals ---------------------------------------------------


def _foreign_staged_cases():
    staged = _staged()
    return [
        None,
        object(),
        200,
        b"staged",
        hpr.HTTPResponseStagingRefused(hpr.KIND_REFUSED, "x"),
        hpr.HTTPResponseStaged(hpr.KIND_REFUSED, 200, staged.head,
                               staged.body),
        hpr.HTTPResponseStaged(hpr.KIND_STAGED, 201, staged.head,
                               staged.body),
        hpr.HTTPResponseStaged(hpr.KIND_STAGED, 200.0, staged.head,
                               staged.body),
        hpr.HTTPResponseStaged(hpr.KIND_STAGED, True, staged.head,
                               staged.body),
        hpr.HTTPResponseStaged(hpr.KIND_STAGED, 200, None, staged.body),
        hpr.HTTPResponseStaged(hpr.KIND_STAGED, 200, b"", staged.body),
        hpr.HTTPResponseStaged(hpr.KIND_STAGED, 200, staged.head,
                               "body"),
        # Foreign head shapes, one fixed content-free cause each.
        hpr.HTTPResponseStaged(hpr.KIND_STAGED, 200, staged.head[:-1],
                               staged.body),
        hpr.HTTPResponseStaged(
            hpr.KIND_STAGED, 200,
            staged.head.replace(b"Connection: close",
                                b"Connection: keep-alive"),
            staged.body),
        hpr.HTTPResponseStaged(
            hpr.KIND_STAGED, 200,
            staged.head.replace(b"Content-Type: application/json",
                                b"Content-Type: text/html"),
            staged.body),
        hpr.HTTPResponseStaged(
            hpr.KIND_STAGED, 200,
            staged.head.replace(b"Content-Length", b"Content-Size"),
            staged.body),
        hpr.HTTPResponseStaged(
            hpr.KIND_STAGED, 200,
            staged.head.replace(b"HTTP/1.1 200 OK",
                                b"HTTP/1.1 201 Created"),
            staged.body),
    ]


@pytest.mark.parametrize("staged", _foreign_staged_cases())
def test_foreign_staged_output_is_refused_before_any_write(staged):
    owner, peer = _pair()
    owner.settimeout(0.9)
    _refused(_deliver(staged, owner), hrd.REASON_STAGED)
    # No write and no state change: the nominated stream stays
    # exactly as observed.
    assert owner.gettimeout() == 0.9
    assert not _pending(peer)
    owner.close()
    peer.close()


def test_foreign_nominated_stream_is_refused_before_any_write():
    staged = _staged()
    unconnected = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    closed = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    closed.close()
    for stream in (None, object(), b"stream", unconnected, closed):
        owner, peer = _pair()
        owner.settimeout(0.9)
        _refused(_deliver(staged, stream), hrd.REASON_STREAM)
        assert owner.gettimeout() == 0.9
        assert not _pending(peer)
        owner.close()
        peer.close()
    unconnected.close()


@pytest.mark.parametrize(
    "chunk", [0, -1, 1.0, "64", True, None, sys.maxsize + 1])
def test_foreign_configured_send_size_is_refused_before_any_write(chunk):
    owner, peer = _pair()
    owner.settimeout(0.9)
    _refused(_deliver(_staged(), owner, chunk=chunk), hrd.REASON_CHUNK)
    assert owner.gettimeout() == 0.9
    assert not _pending(peer)
    owner.close()
    peer.close()


def test_foreign_or_expired_end_is_refused_before_any_write():
    owner, peer = _pair()
    owner.settimeout(0.9)
    staged = _staged()
    now = time.monotonic()
    for end in (5, float("inf"), float("-inf"), float("nan"), True, None,
                "5.0", now + 31.0):
        _refused(_deliver(staged, owner, end=end), hrd.REASON_END)
        assert owner.gettimeout() == 0.9
        assert not _pending(peer)
    _refused(_deliver(staged, owner, end=now - 1.0), DEADLINE)
    assert owner.gettimeout() == 0.9
    assert not _pending(peer)
    owner.close()
    peer.close()


# -- content-free outward representation ----------------------------------------


def test_outcomes_keep_no_secret_bearing_representation(monkeypatch):
    # The pre-first-write refusal and the finite incomplete outcome
    # keep no canary staged fragment in the representation, and the
    # supplied staged value stays intact.
    owner, peer = _pair()
    owner.settimeout(1.25)
    staged = _staged(200, CANARY)
    refused = _deliver(staged, owner, end=time.monotonic() - 1.0)
    _refused(refused, DEADLINE)
    assert CANARY not in repr(refused).encode("utf-8", "replace")
    original_send = socket.socket.send
    state = {"first": True}

    def _fault_after_prefix(self, data, *args, **kwargs):
        if self is owner:
            if state["first"]:
                state["first"] = False
                return original_send(self, data[:4])
            raise OSError("synthetic transport fault")
        return original_send(self, data, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "send", _fault_after_prefix)
    incomplete = _deliver(staged, owner)
    _incomplete(incomplete, hrd.REASON_SEND_FAULTED, True)
    assert CANARY not in repr(incomplete).encode("utf-8", "replace")
    assert staged.body == CANARY  # the supplied staged value intact
    owner.close()
    peer.close()


_PAGE_PNG = b"\x89PNG\r\n\x1a\nsynthetic"
_PAGE_HEAD = (b"HTTP/1.1 200 OK\r\n"
              b"Content-Type: image/png\r\n"
              b"Content-Length: 17\r\n"
              b"Cache-Control: private, no-store\r\n"
              b"X-Content-Type-Options: nosniff\r\n"
              b"Connection: close\r\n\r\n")


def test_page_png_delivers_exact_frame_on_local_socket():
    end = _end()
    staged = hpr.stage_page_png(_PAGE_PNG, end=end, body_cap_bytes=17)
    owner, peer = _pair()
    with owner, peer:
        owner.settimeout(0.9)
        peer.settimeout(0.9)
        _complete(_deliver(staged, owner, end=end, chunk=11))
        expected = _PAGE_HEAD + _PAGE_PNG
        assert _drain(peer, len(expected)) == expected
        assert not _pending(peer)
        assert owner.gettimeout() == 0.9


@pytest.mark.parametrize("changes", [
    pytest.param({"body": b"!" + _PAGE_PNG[1:]}, id="bad-signature"),
    pytest.param({"body": _PAGE_PNG + b"!"}, id="length-mismatch"),
    pytest.param({"head": _PAGE_HEAD.replace(
        b"Cache-Control: private, no-store\r\n", b"")}, id="missing-cache-control"),
    pytest.param({"head": _PAGE_HEAD.replace(
        b"X-Content-Type-Options: nosniff\r\n", b"")}, id="missing-nosniff"),
    pytest.param({"head": _PAGE_HEAD.replace(
        b"private, no-store", b"public")}, id="changed-cache-control"),
    pytest.param({"head": _PAGE_HEAD.replace(
        b"nosniff", b"other")}, id="changed-nosniff"),
    pytest.param({"head": _PAGE_HEAD.replace(
        b"Connection: close", b"Connection: keep-alive")}, id="changed-connection"),
    pytest.param({"status": 201}, id="unsupported-status"),
    pytest.param({"status": 404, "head": _PAGE_HEAD.replace(
        b"200 OK", b"404 Not Found")}, id="owned-status-without-png"),
])
def test_page_png_invalid_frame_is_withheld_before_write(changes):
    end = _end()
    staged = hpr.stage_page_png(_PAGE_PNG, end=end, body_cap_bytes=17)
    altered = dataclasses.replace(staged, **changes)
    owner, peer = _pair()
    with owner, peer:
        owner.settimeout(0.9)
        _refused(_deliver(altered, owner, end=end), hrd.REASON_STAGED)
        assert owner.gettimeout() == 0.9
        assert not _pending(peer)


def test_page_png_expired_original_end_withholds_frame(monkeypatch):
    now = 100.0
    end = 101.0
    clock = time.monotonic
    with monkeypatch.context() as patch:
        patch.setattr(time, "monotonic", lambda: now)
        staged = hpr.stage_page_png(_PAGE_PNG, end=end, body_cap_bytes=17)
        now = end
        owner, peer = _pair()
        with owner, peer:
            owner.settimeout(0.9)
            _refused(_deliver(staged, owner, end=end), pooa._DEADLINE_EXPIRED)
            assert owner.gettimeout() == 0.9
            assert not _pending(peer)
    assert time.monotonic is clock
