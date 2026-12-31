"""Bounded private HTTP/1.1 request-head read witnesses (objective
014, PAR-014-SERVING-HTTP-REQUEST-HEAD-A).

Offline and fully synthetic: every stream, head, bound, ceiling and
end is generated here on an actual test-owned connected stream (a
UNIX socketpair) under one exact caller-owned monotonic end; no
listener, dispatch, connection, supplied_bytes, policy, model or
service is touched.  Witnesses the split request line/fields and
split head terminator with the exact same-read body-prefix bytes
preserved, the real pure envelope admission fed with the separate
Content-Length occurrences kept, the source-span route keeping the
original trusted identifiers through the existing envelope
validation, the declaration multiplicity preserved for the
route-specific body framing decision, the missing authorization
forwarded as absent, the owner retaining the bytes beyond the
current request and owning the close, the finite head cap enforced
before unbounded accumulation with the exact-cap head admitted, the
bounded reads, the original nonrenewing end across fragmented input
and the final result construction, the exact socket state restored
to its prior setting once after any local change, the partial or
expired head as one finite safe refusal releasing no field or
prefix, the strict HTTP/1.1 head syntax (the unsupported transfer
framing, the multiple authorization fields, the undecodable or
malformed field syntax, the unsupported continuation semantics and
the malformed request line), the pre-io stream/bound/ceiling/end
refusals, the fixture-scoped time expiry with the late bytes still
owned by the stream, the interruption identity propagation with the
state restored, and the no source-text refusal representation with
no head material retained in the module frames.  Baseline NOT_RUN.
DHA NONE.
"""

from __future__ import annotations

import io
import socket
import sys
import threading
import time

import pytest

from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_http_request_head as hrh
from slaif_raggedized_helper import private_online_operation_admission as pooa

SAFE_MESSAGE = "http request head refused"
CEILING = 4096
HEAD_BOUND = 8192
READ_BOUND = 1024
DEADLINE = pooa._DEADLINE_EXPIRED
_UNSET = object()
MODULE = "slaif_raggedized_helper.private_online_http_request_head"


def _pair():
    owner, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    return owner, peer


def _end(later=5.0):
    return time.monotonic() + later


def _read(stream, end=_UNSET, head_bound=HEAD_BOUND, read_bound=READ_BOUND,
          ceiling=CEILING):
    return hrh.read_online_http_request_head(
        stream,
        end=_end() if end is _UNSET else end,
        head_bound_bytes=head_bound,
        read_bound_bytes=read_bound,
        body_ceiling_bytes=ceiling,
    )


def _refuse(cause, stream, end=_UNSET, head_bound=HEAD_BOUND,
            read_bound=READ_BOUND, ceiling=CEILING):
    with pytest.raises(hrh.HTTPRequestHeadRefused) as exc:
        _read(stream, end=end, head_bound=head_bound,
              read_bound=read_bound, ceiling=ceiling)
    assert str(exc.value) == SAFE_MESSAGE
    assert exc.value.reason == cause
    return exc.value


def _pending(stream):
    import select as _select

    ready, _, _ = _select.select([stream], [], [], 0)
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


def _module_frames(exc):
    seen = []
    tb = exc.__traceback__
    while tb is not None:
        if tb.tb_frame.f_globals.get("__name__") == MODULE:
            seen.extend(tb.tb_frame.f_locals.values())
        tb = tb.tb_next
    return seen


# -- fixed vocabulary and refusal shape --------------------------------------


def test_public_api_is_the_closed_surface():
    assert hrh.__all__ == [
        "HTTPRequestInput",
        "HTTPRequestHeadHandoff",
        "HTTPRequestHeadRefused",
        "HTTP_REQUEST_HEAD_REASONS",
        "read_online_http_request_head",
    ]
    assert hrh.HTTP_REQUEST_HEAD_REASONS == (
        "stream",
        "bound",
        "refused",
        "online-operation-deadline-expired",
        "head-incomplete",
        "head-oversized",
        "request-line",
        "field-syntax",
        "transfer-framing",
        "continuation",
        "authorization",
        "read-refused",
        "body-ceiling",
        "unknown-method",
        "malformed-target",
        "unknown-route",
        "method-not-allowed",
        "body-framing-missing",
        "body-framing-ambiguous",
        "body-length-exceeds-cap",
        "unexpected-body",
    )
    refusal = hrh.HTTPRequestHeadRefused("stream")
    assert str(refusal) == SAFE_MESSAGE
    assert refusal.reason == "stream"
    with pytest.raises(ValueError):
        hrh.HTTPRequestHeadRefused("nope")


def test_result_reprs_are_redacted():
    envelope = hpe.AdmittedHTTPEnvelope(
        route=hpe.HTTPRouteKind.SEARCH,
        method="POST",
        revision_id=None,
        span_id=None,
        image_id=None,
        body_length=5,
    )
    request_input = hrh.HTTPRequestInput("POST", "/v1/search", ("5",))
    handoff = hrh.HTTPRequestHeadHandoff(
        envelope=envelope,
        request_input=request_input,
        authorization=b"Bearer SECRET-MARKER",
        buffered_suffix=b"SECRET-SUFFIX",
        end=1.0,
    )
    assert repr(request_input) == "HTTPRequestInput(<redacted>)"
    assert repr(handoff) == "HTTPRequestHeadHandoff(<redacted>)"
    assert "SECRET-MARKER" not in repr(handoff)
    assert "SECRET-SUFFIX" not in repr(handoff)
    with pytest.raises(Exception):
        handoff.end = 2.0


# -- the positive owned socket-pair case --------------------------------------


def test_positive_split_head_feeds_the_real_envelope_and_preserves_prefix():
    owner, peer = _pair()
    owner.settimeout(1.25)
    auth = "Bearer 0123456789abcdef"
    body = b'{"question": "split head"}'
    extra = b"TRAILING-BYTES"
    head = (
        b"POST /v1/search HTTP/1.1\r\n"
        b"Authorization: " + auth.encode("ascii") + b"\r\n"
        b"Content-Length: " + str(len(body)).encode("ascii") + b"\r\n"
        b"\r\n"
    )
    # The request line, the fields and the head terminator are each
    # split across reads, and the exact body prefix arrives in the
    # same read as the terminator, while the bytes beyond the
    # current request arrive afterwards.
    fragments = [
        b"POST /v1/se",
        b"arch HTTP/1.1\r\nAuthorization: Bearer 012",
        b"3456789abcdef\r\nContent-L",
        b"ength: " + str(len(body)).encode("ascii") + b"\r\n\r",
        b"\n" + body,
        extra,
    ]
    assert b"".join(fragments) == head + body + extra

    def _split():
        for fragment in fragments:
            peer.sendall(fragment)
            time.sleep(0.06)

    thread = _peer_run(_split)
    end = _end()
    handoff = _read(owner, end=end)
    thread.join(timeout=5.0)
    # The real pure envelope admission over the observed form, with
    # the declaration kept as the exact observed string.
    assert handoff.envelope.route is hpe.HTTPRouteKind.SEARCH
    assert handoff.envelope.method == "POST"
    assert handoff.envelope.body_length == len(body)
    assert handoff.request_input.method == "POST"
    assert handoff.request_input.target == "/v1/search"
    assert handoff.request_input.body_length_declarations == (
        str(len(body)),
    )
    assert handoff.authorization == auth.encode("ascii")
    # The exact body prefix that follows the head terminator, from
    # the same read as the terminator, is preserved byte for byte.
    assert handoff.buffered_suffix == body
    # The same original end is retained in the handoff.
    assert handoff.end == end
    # The owner's exact prior socket state is restored once, and the
    # owner retains the bytes beyond the current request and owns
    # the close.
    assert owner.gettimeout() == 1.25
    assert _pending(owner)
    assert owner.recv(len(extra)) == extra
    owner.close()
    peer.close()


def test_source_span_route_keeps_the_original_trusted_identifiers():
    revision = "sha256:" + "ab" * 32
    span = "cd" * 32
    target = "/v1/sources/%s/spans/%s" % (revision, span)
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(b"GET " + target.encode("ascii") + b" HTTP/1.1\r\n\r\n")
    handoff = _read(owner)
    assert handoff.envelope.route is hpe.HTTPRouteKind.RETAINED_SPAN
    # The original trusted identifiers pass through the existing
    # envelope validation verbatim.
    assert handoff.envelope.revision_id == revision
    assert handoff.envelope.span_id == span
    assert handoff.request_input.method == "GET"
    assert handoff.request_input.target == target
    assert handoff.request_input.body_length_declarations == ()
    # Body-free route: no body expectation, no buffered suffix, and
    # the absent authorization is forwarded as absent.
    assert handoff.envelope.body_length is None
    assert handoff.buffered_suffix == b""
    assert handoff.authorization is None
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_declaration_multiplicity_is_preserved_for_the_envelope():
    # Two separate Content-Length occurrences on the search route:
    # the multiplicity is preserved and the envelope's fixed
    # route-specific framing decision refuses it, re-issued under
    # this entry's own fixed safe message.
    owner, peer = _pair()
    peer.sendall(
        b"POST /v1/search HTTP/1.1\r\n"
        b"Content-Length: 5\r\nContent-Length: 5\r\n\r\n"
    )
    _refuse("body-framing-ambiguous", owner)
    owner.close()
    peer.close()
    # No Content-Length on the search route: the envelope's
    # missing-framing decision, re-issued the same way.
    owner, peer = _pair()
    peer.sendall(b"POST /v1/search HTTP/1.1\r\n\r\n")
    _refuse("body-framing-missing", owner)
    owner.close()
    peer.close()
    # The body-free route admits exactly one empty-length
    # declaration with no body expectation.
    owner, peer = _pair()
    peer.sendall(
        b"GET /healthz HTTP/1.1\r\nContent-Length: 0\r\n\r\n"
    )
    handoff = _read(owner)
    assert handoff.envelope.route is hpe.HTTPRouteKind.HEALTH
    assert handoff.envelope.body_length is None
    assert handoff.request_input.body_length_declarations == ("0",)
    owner.close()
    peer.close()


def test_missing_authorization_is_forwarded_as_absent():
    # The protected search route with no Authorization field: the
    # value is forwarded as absent to the established later policy
    # admission, and the head itself admits.
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b'{"question": "absent auth"}'
    peer.sendall(
        b"POST /v1/search HTTP/1.1\r\n"
        b"Content-Length: " + str(len(body)).encode("ascii") + b"\r\n"
        b"\r\n" + body
    )
    handoff = _read(owner)
    assert handoff.envelope.route is hpe.HTTPRouteKind.SEARCH
    assert handoff.authorization is None
    assert handoff.buffered_suffix == body
    owner.close()
    peer.close()


def test_exact_cap_head_is_admitted():
    # The configured finite head cap, inclusive: a head of exactly
    # the cap including the terminator is admitted in bounded
    # reads.
    head = (
        b"GET /healthz HTTP/1.1\r\n"
        b"X-Cap: " + b"a" * 30 + b"\r\n"
        b"\r\n"
    )
    assert len(head) == 64
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(head)
    handoff = _read(owner, head_bound=64, read_bound=16)
    assert handoff.envelope.route is hpe.HTTPRouteKind.HEALTH
    assert handoff.buffered_suffix == b""
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


# -- the strict head syntax before any handoff --------------------------------


def test_transfer_encoding_is_refused_before_any_handoff():
    owner, peer = _pair()
    peer.sendall(
        b"POST /v1/search HTTP/1.1\r\n"
        b"Transfer-Encoding: chunked\r\nContent-Length: 5\r\n\r\n"
    )

    def _late():
        time.sleep(0.2)
        peer.sendall(b"late-bytes")

    thread = _peer_run(_late)
    _refuse("transfer-framing", owner)
    thread.join(timeout=5.0)
    # No handoff before any further read: the late bytes stay owned
    # by the stream.
    assert _pending(owner)
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "field",
    ["Connection: keep-alive", "Expect: 100-continue"],
)
def test_continuation_semantics_are_refused(field):
    owner, peer = _pair()
    peer.sendall(
        b"GET /healthz HTTP/1.1\r\n" + field.encode("ascii") + b"\r\n\r\n"
    )
    _refuse("continuation", owner)
    owner.close()
    peer.close()


def test_multiple_authorization_fields_are_refused():
    owner, peer = _pair()
    peer.sendall(
        b"POST /v1/search HTTP/1.1\r\n"
        b"Authorization: Bearer one\r\n"
        b"Authorization: Bearer two\r\n"
        b"Content-Length: 1\r\n\r\n"
    )

    def _late():
        time.sleep(0.2)
        peer.sendall(b"late-bytes")

    thread = _peer_run(_late)
    _refuse("authorization", owner)
    thread.join(timeout=5.0)
    # No handoff before any further read: the late bytes stay owned
    # by the stream.
    assert _pending(owner)
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "field",
    [
        b"Host: \xff\r\n",
        b"Host x\r\n",
        b"Host name: x\r\n",
        b"Host:x\r\n",
        b"Host:  x\r\n",
        b"Host: x \r\n",
        b"Host: x\ty\r\n",
        b"Host: \r\n",
    ],
)
def test_malformed_field_syntax_is_refused(field):
    owner, peer = _pair()
    if field.startswith(b"GET"):
        peer.sendall(field)
    else:
        peer.sendall(b"GET /healthz HTTP/1.1\r\n" + field + b"\r\n")
    _refuse("field-syntax", owner)
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "request_line",
    [
        b"GET /healthz HTTP/1.0",
        b"GET /healthz HTTP/1.1 extra",
        b"GET  /healthz HTTP/1.1",
        b" /healthz HTTP/1.1",
        b"GET /healthz",
    ],
)
def test_malformed_request_line_is_refused(request_line):
    owner, peer = _pair()
    peer.sendall(request_line + b"\r\n\r\n")
    _refuse("request-line", owner)
    owner.close()
    peer.close()


# -- the finite head cap and the bounded reads --------------------------------


def test_head_cap_is_enforced_before_unbounded_accumulation():
    owner, peer = _pair()
    peer.sendall(b"HEAD-CAP-MARKER" + b"A" * 32)
    peer.close()
    exc = _refuse("head-oversized", owner, head_bound=32, read_bound=16)
    # The refusal retains no source text or original input.
    assert exc.__cause__ is None
    assert exc.__context__ is None
    assert "HEAD-CAP-MARKER" not in str(exc)
    # The collected head material stays out of the module frames.
    for value in _module_frames(exc):
        if type(value) is bytes:
            assert b"HEAD-CAP-MARKER" not in value
    owner.close()
    peer.close()


def test_partial_head_at_eof_is_one_fixed_incomplete_refusal():
    owner, peer = _pair()
    peer.sendall(b"GET /healthz HTTP/1.1\r\nHo")
    peer.close()
    exc = _refuse("head-incomplete", owner)
    assert exc.__cause__ is None
    assert exc.__context__ is None
    # No field or prefix is released by the refusal.
    for value in _module_frames(exc):
        if type(value) is bytes:
            assert b"healthz" not in value
    owner.close()
    peer.close()


# -- the original end and the socket state ------------------------------------


def test_end_admission_is_checked_before_any_io():
    owner, peer = _pair()
    peer.sendall(b"PENDING-BYTES")
    for end in (
        "soon",
        5,
        float("inf"),
        float("nan"),
        None,
        time.monotonic() + 31.0,
    ):
        _refuse("refused", owner, end=end)
        assert _pending(owner)
    exc = _refuse(DEADLINE, owner, end=time.monotonic() - 1.0)
    assert exc.__cause__ is None
    assert exc.__context__ is None
    assert _pending(owner)
    owner.close()
    peer.close()


def test_foreign_stream_bound_and_ceiling_metadata_are_refused():
    owner, peer = _pair()
    _refuse("stream", io.BytesIO(b"x"))
    for bad in (0, "8192", True, None):
        _refuse("bound", owner, head_bound=bad)
    for bad in (0, 1.5, "1024"):
        _refuse("bound", owner, read_bound=bad)
    for bad in (0, sys.maxsize + 1, "4096", 1.0):
        _refuse("body-ceiling", owner, ceiling=bad)
    owner.close()
    peer.close()


def test_expired_end_across_fragmented_head(monkeypatch):
    # Fixture-scoped time: the head is fragmented (only the first
    # fragment arrived) and the original nonrenewing end crosses
    # during the poll-backed readiness wait of the bounded read.
    owner, peer = _pair()
    owner.settimeout(1.25)
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    end = fake["now"] + 0.4
    peer.sendall(b"GET /healthz HTTP/1.1\r\nHo")
    exc = _refuse(DEADLINE, owner, end=end)
    assert owner.gettimeout() == 1.25
    assert exc.__cause__ is None
    assert exc.__context__ is None
    owner.close()
    peer.close()


def test_expiry_during_fragmented_head_withholds_late_bytes(monkeypatch):
    # Fixture-scoped time across fragmented input: the original end
    # crosses before the second fragment is consumed, the definite
    # deadline refusal releases no field or prefix, and the late
    # bytes stay owned by the stream and stay readable.
    owner, peer = _pair()
    owner.settimeout(1.25)
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    end = fake["now"] + 0.6
    peer.sendall(b"GET /healthz HTTP/1.1\r\nHo")

    def _late():
        time.sleep(0.3)
        fake["now"] += 1.0  # the original end crosses
        peer.sendall(b"st: x\r\n\r\n")

    thread = _peer_run(_late)
    _refuse(DEADLINE, owner, end=end)
    thread.join(timeout=5.0)
    assert owner.gettimeout() == 1.25
    assert _pending(owner)
    assert owner.recv(9) == b"st: x\r\n\r\n"
    owner.close()
    peer.close()


def test_successful_head_read_restores_owner_timeout_once(monkeypatch):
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
    peer.sendall(b"GET /healthz HTTP/1.1\r\n\r\n")
    _read(owner)
    # The transfer runs in the actual nonblocking state: the None
    # state is blocking mode, so the spy observes the real socket
    # state at the transfer.
    assert states == [(False, 0.0)]
    # One owned nonblocking setup, then the owner-state restore to
    # its prior setting once: no relative read timer is ever
    # programmed.
    assert values == [0.0, 1.25]
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_blocking_owner_sentinel_is_restored(monkeypatch):
    values = []
    original = socket.socket.settimeout

    def _spy(self, value):
        values.append(value)
        return original(self, value)

    owner, peer = _pair()
    assert owner.gettimeout() is None  # the blocking sentinel
    monkeypatch.setattr(socket.socket, "settimeout", _spy)
    peer.sendall(b"GET /healthz HTTP/1.1\r\n\r\n")
    _read(owner)
    assert values == [0.0, None]
    assert owner.gettimeout() is None
    owner.close()
    peer.close()


def test_interruption_during_timeout_setting_restores_state(monkeypatch):
    # A non-Exception interruption during the owned nonblocking
    # setup, after the state is already changed: it propagates by
    # identity and the owned original state is restored, because the
    # change is armed before it can touch socket state.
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
        _read(owner)
    assert exc.value is boom
    assert owner.gettimeout() == 1.25  # the original state restored
    owner.close()
    peer.close()


# -- the no source-text refusal representation ---------------------------------


@pytest.mark.parametrize("case", ["authorization", "field-syntax", "expired"])
def test_refusal_keeps_no_head_material_in_the_module_frames(case):
    owner, peer = _pair()
    marker = b"SECRET-AUTH-MARKER"
    if case == "authorization":
        peer.sendall(
            b"POST /v1/search HTTP/1.1\r\n"
            b"Authorization: Bearer " + marker + b"\r\n"
            b"Authorization: Bearer " + marker + b"\r\n"
            b"Content-Length: 1\r\n\r\nx"
        )
        exc = _refuse("authorization", owner)
    elif case == "field-syntax":
        # The undecodable byte makes the whole head undecodable.
        peer.sendall(
            b"GET /healthz HTTP/1.1\r\nX-M: " + marker + b"\xff\r\n\r\n"
        )
        exc = _refuse("field-syntax", owner)
    else:
        peer.sendall(b"GET /healthz HTTP/1.1\r\nX-M: " + marker + b"\r\n\r\n")
        exc = _refuse(DEADLINE, owner, end=time.monotonic() - 1.0)
    # The module's own retained frames only: the test's own helper
    # frames (this file) legitimately hold the supplied bytes while
    # walking the refusal.
    for value in _module_frames(exc):
        if type(value) is bytes:
            assert marker not in value
        if type(value) is str:
            assert marker.decode("ascii") not in value
    assert marker not in str(exc).encode("utf-8")
    assert marker not in repr(exc).encode("utf-8")
    owner.close()
    peer.close()


# -- independent owned-stream controls ----------------------------------------


@pytest.mark.parametrize(
    "head,reason",
    [
        (
            b"GET /healthz HTTP/1.1\r\nHost: local\r\nX-Probe: \xff\r\n\r\n",
            "field-syntax",
        ),
        (b"POST /v1/search HTTP/1.1\r\nHost: local\r\n\r\n",
         "body-framing-missing"),
    ],
)
def test_head_refusal_does_not_retain_the_caught_context(head, reason):
    # The undecodable head and the actual pure-envelope refusal: the
    # fixed refusal is constructed after the caught handler exits, so
    # no caught cause or context is retained on the outward refusal.
    owner, peer = _pair()
    peer.sendall(head)
    exc = _refuse(reason, owner)
    assert exc.__cause__ is None
    assert type(exc.__context__) is type(None)
    owner.close()
    peer.close()


def test_phase_deadline_mapping_keeps_no_caught_marker(monkeypatch):
    # Fixture-scoped time: the original end crosses after the head
    # read completes and during the envelope admission phase: the
    # phase deadline mapping constructs the definite deadline refusal
    # after the caught handler exits, with no caught marker retained.
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(b"GET /healthz HTTP/1.1\r\n\r\n")
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    end = fake["now"] + 5.0
    real_admit = hpe.admit_http_envelope

    def _late_admit(*args, **kwargs):
        fake["now"] = end + 1.0  # the end crosses in the phase
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(hrh, "admit_http_envelope", _late_admit)
    exc = _refuse(DEADLINE, owner, end=end)
    assert exc.__cause__ is None
    assert type(exc.__context__) is type(None)
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_restore_is_owned_once_after_a_scoped_fault(monkeypatch):
    # A scoped fault after the real socket restoration: the
    # restoration is owned exactly once (the fault after the state is
    # touched is not retried), the original state is preserved when
    # observable, and the fault is one fixed content-free refusal.
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(b"GET /healthz HTTP/1.1\r\nHost: local\r\n\r\n")
    original = socket.socket.settimeout
    attempts = []

    def _faulting_restore(stream, timeout):
        result = original(stream, timeout)
        if stream is owner and timeout == 1.25:
            attempts.append(timeout)
            if len(attempts) == 1:
                raise OSError(
                    "synthetic post-restoration observation fault"
                )
        return result

    monkeypatch.setattr(socket.socket, "settimeout", _faulting_restore)
    exc = _refuse("read-refused", owner)
    assert owner.gettimeout() == 1.25  # the original state preserved
    assert attempts == [1.25]  # one owned restoration attempt
    assert exc.__cause__ is None
    assert type(exc.__context__) is type(None)
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "head_bound,read_bound",
    [
        (sys.maxsize + 1, READ_BOUND),
        (HEAD_BOUND, sys.maxsize + 1),
        (sys.maxsize + 1, sys.maxsize + 1),
    ],
)
def test_out_of_range_bound_refuses_before_any_stream_state(
    monkeypatch, head_bound, read_bound
):
    # The configured read bounds beyond the supported transport
    # integer range: the supported exact bounds are validated before
    # any stream state change or read, and the pending synthetic
    # bytes stay with the owner.
    owner, peer = _pair()
    peer.sendall(b"GET /healthz HTTP/1.1\r\nHost: local\r\n\r\n")
    values = []
    original = socket.socket.settimeout

    def _spy(self, value):
        values.append(value)
        return original(self, value)

    monkeypatch.setattr(socket.socket, "settimeout", _spy)
    exc = _refuse(
        "bound", owner, head_bound=head_bound, read_bound=read_bound
    )
    assert values == []  # no stream state change before the refusal
    assert _pending(owner)  # the pending bytes stay with the owner
    assert exc.__cause__ is None
    assert type(exc.__context__) is type(None)
    owner.close()
    peer.close()


def test_eof_observed_at_the_original_end_is_deadline(monkeypatch):
    # The real EOF observed at the original end: the same end is
    # re-observed immediately after the finite read, before
    # classifying its bytes or EOF, so the definite deadline refusal
    # is the outcome, not the incomplete-head cause.
    from types import SimpleNamespace

    owner, peer = _pair()
    peer.shutdown(socket.SHUT_WR)
    before = time.monotonic()
    end = before + 0.5
    observed = [before]
    original = socket.socket.recv

    def _observe_eof(stream, *args, **kwargs):
        result = original(stream, *args, **kwargs)
        if stream is owner:
            assert result == b""
            observed[0] = end
        return result

    monkeypatch.setattr(
        hrh, "time", SimpleNamespace(monotonic=lambda: observed[0])
    )
    monkeypatch.setattr(socket.socket, "recv", _observe_eof)
    exc = _refuse(DEADLINE, owner, end=end)
    assert exc.__cause__ is None
    assert type(exc.__context__) is type(None)
    owner.close()
    peer.close()


def test_largest_supported_bounds_receive_a_short_head_in_bounded_chunks(
    monkeypatch
):
    # Both configured bounds at the largest admitted transport value:
    # the bounded per-receive discipline keeps every transfer under
    # the internal transport chunk limit, so the short ordinary head
    # is admitted with the health route, the owner's timeout state
    # restored and the same-read suffix bytes preserved.
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(b"GET /healthz HTTP/1.1\r\nHost: local\r\n\r\n")
    lengths = []
    original = socket.socket.recv

    def _bounded(stream, *args, **kwargs):
        assert args and type(args[0]) is int and 1 <= args[0] <= 65536
        lengths.append(args[0])
        return original(stream, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "recv", _bounded)
    handoff = _read(owner, head_bound=sys.maxsize, read_bound=sys.maxsize)
    assert handoff.envelope.route is hpe.HTTPRouteKind.HEALTH
    assert handoff.buffered_suffix == b""
    assert owner.gettimeout() == 1.25
    assert all(type(length) is int and 1 <= length <= 65536
               for length in lengths)
    owner.close()
    peer.close()
