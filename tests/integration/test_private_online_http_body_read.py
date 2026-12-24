"""Bounded fixed-length online body read witnesses (objective 014,
PAR-014-SERVING-FIXED-BODY-READ-A).

Offline and fully synthetic: every stream, body, declaration, ceiling
and end is generated here on an actual test-owned connected stream
(a UNIX socketpair) under one exact caller-owned monotonic end; no
listener, header parse, dispatch, connection, supplied_bytes, policy,
model or service is touched.  Witnesses the split writes, the
existing buffered prefix, the real user-space retained prefix the
input owner already holds (prefix-only and prefix-plus-stream, with
the body and following bytes held at the relevant cut while the
socket itself carries no pending body), the buffered following bytes
at the accepted input owner boundary, the
exact declared length in finite chunks, the body-free no-read, the
early EOF, the closed owned stream, the invalid or above-cap
metadata, the expiry during an actual blocked read, the late
complete body remaining withheld on the stream, the end crossing
during the timeout restore, the end crossing during the owned
nonblocking setup before any transfer, the poll-backed readiness
wait bounded by the remaining original end across the supported
descriptor range, the setup fault after touching the state, the
readiness race as one fixed read-refused with no second transfer,
plus the fixed content-free outward failures, no downstream body
parse on incomplete input, the strict body parser as the next
owner after a complete read, the one owned actual nonblocking
socket state at the transfer with the owner timeout restored once
when changed and no relative read timer, the pre-io entry refusals
keeping no supplied prefix reference in the module frames, the
timeout-state observation fault, and the no secret-bearing refusal
representation with no collected fragment retained in the outward
frame.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import fcntl
import io
import resource
import select
import socket
import sys
import threading
import time

import pytest

from slaif_raggedized_helper import private_online_http_body_read as pbr
from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_request_body as rob

SAFE_MESSAGE = "fixed body read refused"
CEILING = 4096
DEADLINE = pooa._DEADLINE_EXPIRED
_UNSET = object()


def _pair():
    owner, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    return owner, peer


def _envelope(
    kind,
    method=None,
    body_length=None,
    route=None,
    revision_id=None,
    span_id=None,
    image_id=None,
):
    if method is None:
        method = hpe.ROUTE_METHODS[kind]
    return hpe.AdmittedHTTPEnvelope(
        route=route if route is not None else kind,
        method=method,
        revision_id=revision_id,
        span_id=span_id,
        image_id=image_id,
        body_length=body_length,
    )


def _search(body_length, **overrides):
    return _envelope(hpe.HTTPRouteKind.SEARCH, body_length=body_length, **overrides)


def _end(later=5.0):
    return time.monotonic() + later


def _read(stream, envelope, end=_UNSET, ceiling=CEILING, prefix=_UNSET):
    if prefix is _UNSET:
        return pbr.read_fixed_online_body(
            stream,
            envelope,
            end=_end() if end is _UNSET else end,
            body_ceiling_bytes=ceiling,
        )
    return pbr.read_fixed_online_body(
        stream,
        envelope,
        end=_end() if end is _UNSET else end,
        body_ceiling_bytes=ceiling,
        retained_prefix=prefix,
    )


def _refuse(cause, stream, envelope, end=_UNSET, ceiling=CEILING, prefix=_UNSET):
    with pytest.raises(pbr.FixedBodyReadRefused) as exc:
        _read(stream, envelope, end=end, ceiling=ceiling, prefix=prefix)
    assert str(exc.value) == SAFE_MESSAGE
    assert exc.value.reason == cause
    return exc.value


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


# -- fixed vocabulary and refusal shape ------------------------------------


def test_fixed_vocabulary_is_closed():
    assert pbr.FIXED_BODY_READ_REASONS == (
        "envelope",
        "stream",
        "ceiling",
        "body-length-exceeds-cap",
        "short-read",
        "read-refused",
        DEADLINE,
        "refused",
    )
    assert DEADLINE == "online-operation-deadline-expired"
    refusal = pbr.FixedBodyReadRefused("short-read")
    assert str(refusal) == SAFE_MESSAGE
    assert refusal.reason == "short-read"
    with pytest.raises(ValueError):
        pbr.FixedBodyReadRefused("nope")


def test_refusal_carries_no_chain():
    # A definite expiry observed before any I/O still leaves the
    # fixed content-free refusal with no caught cause or context
    # retained on it.
    owner, peer = _pair()
    exc = _refuse(DEADLINE, owner, _search(64), end=time.monotonic() - 1.0)
    assert exc.__cause__ is None
    assert exc.__context__ is None
    owner.close()
    peer.close()


# -- bounded read over the actual connected stream --------------------------


def test_split_writes_collect_exact_declared_bytes():
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"s" * 64

    def _split():
        for i in range(0, 64, 16):
            peer.sendall(body[i : i + 16])
            time.sleep(0.05)

    thread = _peer_run(_split)
    got = _read(owner, _search(64))
    thread.join(timeout=5.0)
    assert got == body
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_existing_buffered_prefix_is_accounted():
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = bytes(range(120))
    peer.sendall(body[:80])
    assert _pending(owner)  # already buffered by the input owner

    def _suffix():
        time.sleep(0.2)
        peer.sendall(body[80:])

    thread = _peer_run(_suffix)
    got = _read(owner, _search(120))
    thread.join(timeout=5.0)
    assert got == body
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_buffered_prefix_only_body_is_read_from_the_accepted_input():
    # The whole declared body already buffered at the accepted input
    # owner boundary: the read is satisfied entirely from the buffer
    # with no further peer activity, and exactly the declared bytes
    # are consumed.
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = bytes(range(120))
    peer.sendall(body)
    assert _pending(owner)  # the entire body already buffered
    got = _read(owner, _search(len(body)))
    assert got == body
    assert not _pending(owner)  # exactly the declared bytes consumed
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_buffered_prefix_with_following_bytes_is_preserved():
    # The declared body and the following bytes already buffered at
    # the accepted input owner boundary: the read releases exactly
    # the declared body, and the following bytes stay retained by the
    # owner.
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"p" * 96
    trailer = b"KEPT-FOLLOWING-BYTES"
    peer.sendall(body + trailer)
    assert _pending(owner)
    got = _read(owner, _search(len(body)))
    assert got == body
    assert _pending(owner)
    assert owner.recv(len(trailer)) == trailer
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_user_space_retained_prefix_only_body_is_read_without_socket_io(
    monkeypatch,
):
    # The whole declared body and the following bytes already held
    # in the input owner's own user-space buffer: the socket itself
    # carries no pending body at that cut, the read is satisfied
    # entirely from the retained prefix with no socket read and no
    # timeout state change, only the declared part is consumed, and
    # the unconsumed suffix stays retained by the owner.
    recvs = []
    original_recv = socket.socket.recv

    def _recv_spy(self, size):
        recvs.append(size)
        return original_recv(self, size)

    original_settimeout = socket.socket.settimeout
    values = []

    def _settimeout_spy(self, value):
        values.append(value)
        return original_settimeout(self, value)

    owner, peer = _pair()
    owner.settimeout(1.25)  # the owner sentinel before any spy
    monkeypatch.setattr(socket.socket, "recv", _recv_spy)
    monkeypatch.setattr(socket.socket, "settimeout", _settimeout_spy)
    body = b"u" * 80
    trailer = b"USER-SPACE-SUFFIX"
    retained = body + trailer  # held in the owner's user-space buffer
    assert not _pending(owner)  # the socket carries no pending body
    got = _read(owner, _search(len(body)), prefix=retained)
    assert got == body
    assert recvs == []  # no socket read at all
    assert values == []  # no timeout state change at all
    assert owner.gettimeout() == 1.25
    assert retained[: len(body)] == body  # only the declared part
    assert retained[len(body) :] == trailer  # suffix stays retained
    owner.close()
    peer.close()


def test_user_space_retained_prefix_plus_stream_collects_exact_declared(
    monkeypatch,
):
    # The declared body split at the owner cut: the prefix held in
    # the input owner's user-space buffer and the remainder on the
    # accepted stream: the read consumes only the stream remainder
    # and collects exactly the declared bytes.
    sizes = []
    original = socket.socket.recv

    def _spy(self, size):
        sizes.append(size)
        return original(self, size)

    monkeypatch.setattr(socket.socket, "recv", _spy)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = bytes(range(120))
    prefix = body[:40]  # held in the owner's user-space buffer
    peer.sendall(body[40:])  # the remainder on the accepted stream
    assert _pending(owner)
    got = _read(owner, _search(120), prefix=prefix)
    assert got == body
    assert all(1 <= size <= pbr._READ_CHUNK for size in sizes)
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_following_bytes_the_owner_retains_are_preserved():
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"b" * 64
    trailer = b"TRAILER-KEPT-BY-OWNER"
    peer.sendall(body + trailer)
    got = _read(owner, _search(64))
    assert got == body
    assert owner.recv(len(trailer)) == trailer
    owner.close()
    peer.close()


def test_zero_declared_length_returns_empty_body_without_reading(
    monkeypatch,
):
    values = []
    original = socket.socket.settimeout

    def _spy(self, value):
        values.append(value)
        return original(self, value)

    owner, peer = _pair()
    owner.settimeout(1.25)  # the owner sentinel before any spy
    monkeypatch.setattr(socket.socket, "settimeout", _spy)
    peer.sendall(b"STILL-HELD")
    got = _read(owner, _search(0))
    assert got == b""
    assert values == []  # no timeout state change at all
    assert owner.gettimeout() == 1.25
    assert _pending(owner)
    assert owner.recv(10) == b"STILL-HELD"
    owner.close()
    peer.close()


def test_body_free_route_performs_no_body_io():
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(b"LEFT-ON-STREAM")
    envelope = _envelope(hpe.HTTPRouteKind.HEALTH)
    got = _read(owner, envelope, prefix=b"HELD-BY-OWNER")
    assert got is None
    assert owner.gettimeout() == 1.25
    assert _pending(owner)
    assert owner.recv(14) == b"LEFT-ON-STREAM"
    owner.close()
    peer.close()


def test_multi_chunk_read_assembles_exact_declared_bytes(monkeypatch):
    owner, peer = _pair()
    receives = []
    original = socket.socket.recv

    def _spy(self, size):
        chunk = original(self, size)
        if self is owner:
            receives.append((size, len(chunk)))
        return chunk

    monkeypatch.setattr(socket.socket, "recv", _spy)
    owner.settimeout(1.25)
    declared = 2 * pbr._READ_CHUNK + 100
    body = b"m" * declared
    thread = _peer_run(lambda: peer.sendall(body))
    got = _read(owner, _search(declared), ceiling=declared)
    thread.join(timeout=5.0)
    assert got == body
    remaining = declared
    for requested, received in receives:
        assert requested == min(remaining, pbr._READ_CHUNK)
        assert 0 < received <= requested
        remaining -= received
    assert remaining == 0
    assert len(receives) >= 3
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


# -- fixed content-free failures --------------------------------------------


def test_early_eof_leaves_fixed_short_read_refusal():
    owner, peer = _pair()
    body = b"x" * 64
    peer.sendall(body[:10])
    peer.close()
    exc = _refuse("short-read", owner, _search(64))
    assert exc.__cause__ is None
    assert exc.__context__ is None
    owner.close()


def test_closed_owned_stream_leaves_fixed_refusal():
    owner, peer = _pair()
    owner.settimeout(1.25)
    owner.close()
    exc = _refuse("read-refused", owner, _search(64))
    assert exc.__cause__ is None
    assert exc.__context__ is None
    peer.close()


def test_foreign_stream_is_refused():
    envelope = _search(64)
    for stream in (None, b"raw", 42, io.BytesIO(b"0123456789"), "stream"):
        _refuse("stream", stream, envelope)


def test_foreign_retained_prefix_is_refused_before_any_read():
    owner, peer = _pair()
    peer.sendall(b"PENDING-BYTES")
    for prefix in (None, 42, "raw", bytearray(b"x"), memoryview(b"x"), (1,)):
        _refuse("refused", owner, _search(64), prefix=prefix)
        assert _pending(owner)  # nothing was read
    owner.close()
    peer.close()


def test_invalid_envelope_metadata_is_refused_before_any_read():
    cases = (
        None,
        42,
        b"raw",
        {"route": "search"},
        hpe.HTTPEnvelopeRefused("body-ceiling"),
        _envelope(hpe.HTTPRouteKind.SEARCH, body_length=64, route="search"),
        _search(64, method="GET"),
        _envelope(hpe.HTTPRouteKind.HEALTH, method="POST"),
        _search(64, method="PATCH"),
        _search(64, method=42),
        _search(None),
        _search(True),
        _search("7"),
        _search(-1),
        _envelope(hpe.HTTPRouteKind.HEALTH, body_length=7),
        _search(64, revision_id="sha256:" + "0" * 64),
        _search(64, span_id="a" * 64),
        _search(64, image_id="img-0001"),
        _envelope(
            hpe.HTTPRouteKind.HEALTH,
            revision_id="sha256:" + "0" * 64,
        ),
        _envelope(hpe.HTTPRouteKind.REVISION, revision_id="sha256:zz"),
    )
    for envelope in cases:
        owner, peer = _pair()
        peer.sendall(b"PENDING-BYTES")
        _refuse("envelope", owner, envelope)
        assert _pending(owner)  # nothing was read
        owner.close()
        peer.close()


def test_invalid_ceiling_is_refused_before_any_read():
    for ceiling in (0, -1, 1.0, True, None, "4096", sys.maxsize + 1):
        owner, peer = _pair()
        peer.sendall(b"PENDING-BYTES")
        _refuse("ceiling", owner, _search(64), ceiling=ceiling)
        assert _pending(owner)
        owner.close()
        peer.close()


def test_end_metadata_is_checked_before_any_read():
    owner, peer = _pair()
    peer.sendall(b"PENDING-BYTES")
    envelope = _search(64)
    malformed = ("soon", 5, float("inf"), float("nan"), None)
    for end in (*malformed, time.monotonic() + 31.0):
        _refuse("refused", owner, envelope, end=end)
        assert _pending(owner)
    exc = _refuse(DEADLINE, owner, envelope, end=time.monotonic() - 1.0)
    assert exc.__cause__ is None
    assert exc.__context__ is None
    owner.close()
    peer.close()


def test_declared_above_cap_is_refused_before_any_read():
    owner, peer = _pair()
    peer.sendall(b"PENDING-BYTES")
    _refuse("body-length-exceeds-cap", owner, _search(CEILING + 1))
    assert _pending(owner)
    owner.close()
    peer.close()


def test_exact_ceiling_length_is_admitted_and_read():
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"c" * CEILING
    thread = _peer_run(lambda: peer.sendall(body))
    got = _read(owner, _search(CEILING))
    thread.join(timeout=5.0)
    assert got == body
    owner.close()
    peer.close()


def test_platform_maximum_declaration_requests_finite_chunks(monkeypatch):
    # The exact platform-maximum declaration against immediate EOF:
    # the read requests only finite chunks under the existing ceiling
    # and still leaves the fixed short-read refusal.
    sizes = []
    original = socket.socket.recv

    def _spy(self, size):
        sizes.append(size)
        return original(self, size)

    monkeypatch.setattr(socket.socket, "recv", _spy)
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.close()  # immediate EOF
    _refuse("short-read", owner, _search(sys.maxsize), ceiling=sys.maxsize)
    assert sizes and all(1 <= size <= pbr._READ_CHUNK for size in sizes)
    owner.close()


# -- one original end bounds the blocked read and the handoff ----------------


def test_expiry_during_actual_blocked_read():
    owner, peer = _pair()
    owner.settimeout(1.25)
    start = time.monotonic()
    exc = _refuse(DEADLINE, owner, _search(64), end=time.monotonic() + 0.4)
    elapsed = time.monotonic() - start
    assert elapsed >= 0.3  # the read actually blocked on the stream
    assert exc.__cause__ is None
    assert exc.__context__ is None
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_late_complete_body_stays_withheld_on_the_stream():
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"late" * 16

    def _late():
        time.sleep(0.6)
        peer.sendall(body)

    thread = _peer_run(_late)
    _refuse(DEADLINE, owner, _search(len(body)), end=time.monotonic() + 0.3)
    thread.join(timeout=5.0)
    assert _pending(owner)
    assert owner.recv(len(body)) == body
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_end_crossing_during_timeout_restore_refuses(monkeypatch):
    # The original end crossing during the actual timeout restore:
    # the complete body is read, the owner's timeout state is
    # restored, and the end re-observed after that restore releases
    # no usable body.
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"r" * 32
    peer.sendall(body)
    original = socket.socket.settimeout

    def _slow_restore(self, value):
        original(self, value)
        if value == 1.25:  # the owner-state restore
            time.sleep(0.6)

    monkeypatch.setattr(socket.socket, "settimeout", _slow_restore)
    _refuse(DEADLINE, owner, _search(len(body)), end=time.monotonic() + 0.5)
    assert owner.gettimeout() == 1.25  # the owner's state was restored
    owner.close()
    peer.close()


def test_successful_read_restores_owner_timeout_once(monkeypatch):
    values = []
    states = []
    original = socket.socket.settimeout
    original_recv = socket.socket.recv

    def _spy(self, value):
        values.append(value)
        return original(self, value)

    def _observe(self, size):
        if self is owner:
            states.append((self.getblocking(), self.gettimeout()))
        return original_recv(self, size)

    owner, peer = _pair()
    owner.settimeout(1.25)  # the owner sentinel before any spy
    monkeypatch.setattr(socket.socket, "settimeout", _spy)
    monkeypatch.setattr(socket.socket, "recv", _observe)
    body = b"o" * 64
    peer.sendall(body)
    got = _read(owner, _search(64))
    assert got == body
    # The transfer runs in the actual nonblocking state: the None
    # state is blocking mode, so the spy observes the real socket
    # state at the transfer.
    assert states == [(False, 0.0)]
    # One owned nonblocking setup, then the owner-state restore
    # once: no relative read timer is ever programmed.
    assert values == [0.0, 1.25]
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_end_crossing_during_setup_refuses_before_any_transfer(
    monkeypatch,
):
    # The original end crossing during the owned nonblocking setup:
    # the exact end is rechecked after the setup and before any
    # readiness wait or transfer, so no body bytes are consumed past
    # the original end and no relative read timer is ever programmed.
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"t" * 64
    peer.sendall(body)
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    end = fake["now"] + 0.5
    original = socket.socket.settimeout
    values = []

    def _late_setup(self, value):
        values.append(value)
        original(self, value)
        fake["now"] += 1.0  # the end crosses during the setup

    monkeypatch.setattr(socket.socket, "settimeout", _late_setup)
    _refuse(DEADLINE, owner, _search(len(body)), end=end)
    assert values == [0.0, 1.25]  # setup then restore, no read timer
    assert _pending(owner)  # the body bytes were not consumed
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_readiness_wait_is_bounded_by_the_remaining_end(monkeypatch):
    # The setup step consumes part of the budget but returns before
    # the end: the actual poll-backed readiness wait is bounded by
    # what remains of the original end, not by the full budget, and
    # a readiness wait that consumes the remainder releases no body
    # bytes.
    owner, peer = _pair()
    owner.settimeout(1.25)
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    end = fake["now"] + 0.4
    values = []
    state = {"cost": False}
    original = socket.socket.settimeout

    def _costly_setup(self, value):
        values.append(value)
        original(self, value)
        if not state["cost"]:
            state["cost"] = True
            fake["now"] += 0.3  # 75% of the budget consumed by setup

    monkeypatch.setattr(socket.socket, "settimeout", _costly_setup)
    polls = []

    class _Poller:
        def register(self, stream, event):
            pass

        def select(self, timeout):
            polls.append(timeout)
            return []

        def close(self):
            pass

    monkeypatch.setattr(pbr.selectors, "PollSelector", _Poller)
    _refuse(DEADLINE, owner, _search(64), end=end)
    assert values == [0.0, 1.25]  # setup then restore, no read timer
    # the readiness wait is bounded by what remains of the original
    # end after the setup cost, in the poller's seconds
    assert len(polls) == 1
    assert 99 / 1000 <= polls[0] <= 101 / 1000
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_readiness_wait_works_beyond_the_select_descriptor_limit():
    # The accepted connected stream with a valid descriptor at the
    # legacy select range limit: the poll-backed readiness wait
    # covers the socket across its supported descriptor range, so
    # the bounded read works where the legacy select range no
    # longer does.
    owner, peer = _pair()
    limit = None
    try:
        try:
            descriptor = fcntl.fcntl(
                owner.fileno(), fcntl.F_DUPFD_CLOEXEC, 1024
            )
        except OSError:
            # the platform fd table does not reach the legacy
            # select range under the current soft limit: raise the
            # soft limit to the hard limit and retry once
            limit = resource.getrlimit(resource.RLIMIT_NOFILE)
            resource.setrlimit(
                resource.RLIMIT_NOFILE, (limit[1], limit[1])
            )
            descriptor = fcntl.fcntl(
                owner.fileno(), fcntl.F_DUPFD_CLOEXEC, 1024
            )
        owner.close()  # the original low descriptor is released
        selected = socket.socket(fileno=descriptor)
        assert selected.fileno() >= 1024
        body = b"d" * 64
        peer.sendall(body)
        got = _read(selected, _search(64))
        assert got == body
        assert selected.gettimeout() is None
        selected.close()
        peer.close()
    finally:
        if limit is not None:
            resource.setrlimit(resource.RLIMIT_NOFILE, limit)


def test_readiness_race_is_one_fixed_read_refusal(monkeypatch):
    # A readiness race: the nonblocking transfer faults even
    # though readiness reported: that failed transfer is the one
    # fixed read-refused outcome with no second transfer, and the
    # unread bytes stay owned by the stream.
    counts = []
    state = {"first": True}
    original_recv = socket.socket.recv

    def _race(self, size):
        if self is owner:
            counts.append(size)
            if state["first"]:
                state["first"] = False
                raise BlockingIOError("synthetic readiness race")
        return original_recv(self, size)

    monkeypatch.setattr(socket.socket, "recv", _race)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"race" * 16
    peer.sendall(body)
    exc = _refuse("read-refused", owner, _search(len(body)))
    # one failed transfer only: no second transfer was attempted
    assert counts == [64]
    assert exc.__cause__ is None
    assert exc.__context__ is None
    assert owner.gettimeout() == 1.25
    assert _pending(owner)  # the unread bytes still owned by the stream
    assert owner.recv(len(body)) == body
    owner.close()
    peer.close()


def test_setup_fault_after_touching_state_restores_owner_state(monkeypatch):
    # An ordinary setup fault after the state is already changed: the
    # owned original state is restored, and the fault is the one fixed
    # content-free refusal.
    owner, peer = _pair()
    owner.settimeout(1.25)
    original = socket.socket.settimeout

    def _failing_setup(self, value):
        if value == 0.0:  # the owned actual nonblocking setup
            original(self, value)  # the state is already changed
            raise OSError("setup fault")
        return original(self, value)

    monkeypatch.setattr(socket.socket, "settimeout", _failing_setup)
    exc = _refuse("read-refused", owner, _search(64))
    assert exc.__cause__ is None
    assert exc.__context__ is None
    assert owner.gettimeout() == 1.25  # the owned original state restored
    owner.close()
    peer.close()


def test_interruption_during_timeout_setting_restores_state(monkeypatch):
    # A non-Exception interruption during the owned nonblocking setup,
    # after the state is already changed: it propagates by identity
    # and the owned original state is restored, because the change is
    # armed before it can touch socket state.
    class _Interrupt(BaseException):
        pass

    owner, peer = _pair()
    owner.settimeout(1.25)
    boom = _Interrupt()
    state = {"boom": False}
    original = socket.socket.settimeout

    def _interrupting_setting(self, value):
        original(self, value)  # the state is already changed
        if not state["boom"]:
            state["boom"] = True
            raise boom

    monkeypatch.setattr(socket.socket, "settimeout", _interrupting_setting)
    with pytest.raises(BaseException) as exc:
        _read(owner, _search(64))
    assert exc.value is boom
    assert owner.gettimeout() == 1.25  # the original state restored
    owner.close()
    peer.close()


def test_short_read_refusal_keeps_no_prefix_reference_in_the_frames():
    # The ordinary short-read refusal: the supplied retained prefix
    # stays out of the module's own retained frames in the outward
    # refusal frame; the caller-owned bytes stay with the owner.
    owner, peer = _pair()
    prefix = b"PREFIX-FRAGMENT"
    peer.close()  # definite end of stream before the declared length
    exc = _refuse("short-read", owner, _search(32), prefix=prefix)
    seen = []
    tb = exc.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_name in (
            "read_fixed_online_body",
            "_read_bounded_body",
        ):
            seen.extend(tb.tb_frame.f_locals.values())
        tb = tb.tb_next
    assert prefix not in seen
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "case",
    ["expired", "above-cap", "malformed-end"],
)
def test_pre_io_refusal_keeps_no_supplied_prefix_in_the_frames(case):
    # The pre-io entry refusals: the supplied retained prefix stays
    # out of the module's own retained frames in the outward refusal
    # frame, because the prefix cleanup wraps the entire entry.
    prefix = b"PRE-IO-PREFIX"
    owner, peer = _pair()
    if case == "expired":
        exc = _refuse(
            DEADLINE,
            owner,
            _search(3),
            end=time.monotonic() - 1.0,
            prefix=prefix,
        )
    elif case == "above-cap":
        exc = _refuse(
            "body-length-exceeds-cap",
            owner,
            _search(CEILING + 1),
            prefix=prefix,
        )
    else:
        exc = _refuse("refused", owner, _search(3), end="soon", prefix=prefix)
    # The product module's own retained frames only: the test's own
    # helper frames (this file) legitimately hold the supplied prefix
    # while walking the refusal.
    module = "slaif_raggedized_helper.private_online_http_body_read"
    seen = []
    tb = exc.__traceback__
    while tb is not None:
        if tb.tb_frame.f_globals.get("__name__") == module:
            seen.extend(tb.tb_frame.f_locals.values())
        tb = tb.tb_next
    assert not any(type(value) is bytes and prefix in value for value in seen)
    owner.close()
    peer.close()


def test_timeout_observation_fault_leaves_fixed_refusal(monkeypatch):
    def _boom(self):
        raise OSError("observation fault")

    monkeypatch.setattr(socket.socket, "gettimeout", _boom)
    owner, peer = _pair()
    exc = _refuse("read-refused", owner, _search(64))
    assert exc.__cause__ is None
    assert exc.__context__ is None
    owner.close()
    peer.close()


# -- the strict body parser stays the next owner -----------------------------


def test_no_downstream_body_parse_on_incomplete_input(monkeypatch):
    calls = []
    monkeypatch.setattr(
        rob, "admit_online_request_body", lambda *args, **kwargs: calls.append(1)
    )
    owner, peer = _pair()
    payload = b'{"question": "only part of the body"}'
    peer.sendall(payload[:15])
    peer.close()
    _refuse("short-read", owner, _search(len(payload)))
    assert calls == []
    owner.close()
    peer.close()


def test_complete_read_feeds_the_strict_body_parser():
    owner, peer = _pair()
    owner.settimeout(1.25)
    payload = b'{"question": "bounded question"}'
    thread = _peer_run(lambda: peer.sendall(payload))
    body = _read(owner, _search(len(payload)))
    thread.join(timeout=5.0)
    assert body == payload
    admitted = rob.admit_online_request_body(
        body, route=rob.OnlineRoute.SEARCH, body_ceiling_bytes=CEILING
    )
    assert admitted.route is rob.OnlineRoute.SEARCH
    assert admitted.body_bytes == len(payload)
    owner.close()
    peer.close()


# -- content-free representations and interruptions --------------------------


def test_refusal_keeps_no_secret_bearing_representation():
    owner, peer = _pair()
    marker = b"SECRET-BODY-MARKER"
    body = marker + b"p" * (64 - len(marker))
    peer.sendall(body[: len(marker) + 8])
    peer.close()
    exc = _refuse("short-read", owner, _search(len(body)))
    assert marker not in str(exc).encode("utf-8")
    assert marker not in repr(exc).encode("utf-8")
    assert exc.__cause__ is None
    assert exc.__context__ is None
    owner.close()


def test_refusal_traceback_keeps_no_collected_fragment():
    # The partial EOF refusal: the already read fragment stays out of
    # the module's own retained frames in the outward refusal frame
    # (the fixed empty retained-prefix default carries no content).
    owner, peer = _pair()
    marker = b"PARTIAL-BODY-MARKER"
    body = marker + b"q" * (64 - len(marker))
    peer.sendall(body[:20])
    peer.close()
    exc = _refuse("short-read", owner, _search(len(body)))
    tb = exc.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_name in (
            "read_fixed_online_body",
            "_read_bounded_body",
        ):
            for value in tb.tb_frame.f_locals.values():
                if type(value) is bytes:
                    assert marker not in value
        tb = tb.tb_next
    owner.close()


def test_non_exception_interruption_propagates_by_identity(monkeypatch):
    class _Interrupt(BaseException):
        pass

    owner, peer = _pair()
    owner.settimeout(1.25)
    boom = _Interrupt()
    calls = []

    def _interrupt(end):
        calls.append(end)
        raise boom

    monkeypatch.setattr(pbr, "_still_within", _interrupt)
    with pytest.raises(BaseException) as exc:
        _read(owner, _search(64))
    assert exc.value is boom
    assert len(calls) == 1  # interrupted inside the bounded read
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()
