"""Private listener continuity over disposable Unix sockets and synthetic work."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
import json
import os
from queue import Queue
import re
import socket
from threading import Barrier, Lock, local as thread_local
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import raw_snapshot_query as query
from slaif_raggedized_helper import rerank_local_transport as local
from slaif_raggedized_helper.rerank_local_transport import (
    RerankLocalClient,
    RerankLocalTransport,
    RerankReadiness,
    RerankTransportError,
    RerankTransportRefusal,
    encode_request,
)
from slaif_raggedized_helper.rerank_request_ownership import Outcome, RUNNING
from slaif_raggedized_helper.rerank_wire import RerankWireError, RerankWireExecuted

from test_rerank_local_transport import MODEL_FP, OTHER_FP, TOKENIZER_FP, _root, _wait
from test_rerank_local_transport import _wire_request as request_for

CHECKED_GET = "/internal/v1/checked-readiness"
CHECKED_POST = "/internal/v1/checked-rerank"
LEGACY_GET = "/internal/v1/readiness"
LEGACY_POST = "/internal/v1/rerank"
MARKER = "ab" * 16
OTHER_MARKER = "cd" * 16
IDENTITY_MISMATCH = b'{"error":"identity mismatch"}'
SCORES = {"p1": -0.5, "p2": 1.25}
WARMED = RerankReadiness("warmed", MODEL_FP, TOKENIZER_FP)


@pytest.fixture
def root(tmp_path):
    return _root(tmp_path, "r")


def _client(root, **kwargs):
    return RerankLocalClient(
        root,
        expected_model_fingerprint=MODEL_FP,
        expected_tokenizer_fingerprint=TOKENIZER_FP,
        **kwargs,
    )


@contextmanager
def _listener(root, *, warmed=True):
    starts = Queue()
    scored = []
    calls = []
    worker = SimpleNamespace(
        start=starts.put_nowait,
        cancel=lambda work: server.stop_ack(work.operation),
        warm=lambda: None,
        stop=lambda: None,
    )
    server = RerankLocalTransport(
        root, os.getuid(), worker, model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=TOKENIZER_FP, clock=time.monotonic,
    )
    with pytest.MonkeyPatch.context() as patch:
        for name in ("admit", "dispatch"):
            original = getattr(server._owner, name)

            def observe(*args, original=original, name=name):
                calls.append(name)
                return original(*args)

            patch.setattr(server._owner, name, observe)
        try:
            server.open()
            if warmed:
                assert server.warm()
            yield SimpleNamespace(server=server, starts=starts, scored=scored, calls=calls)
        finally:
            assert server.close()
            assert server.close()
            assert not server.socket_path.exists()
            assert server.connections == server.owned_threads == 0
            assert server.pending_count == server.inflight_count == 0


def _score(worker, client, request):
    with ThreadPoolExecutor(1) as pool:
        future = pool.submit(client.rerank, request)
        work = worker.starts.get(timeout=3)
        assert work.wire == request
        assert _wait(lambda: worker.server.state(work.operation) == RUNNING, timeout=3)
        receipt = worker.server.submit_result(work.operation, SCORES, 0.001, 0.002)
        assert isinstance(receipt, Outcome)
        worker.scored.append(work.operation)
        result = future.result(timeout=3)
    assert result == RerankWireExecuted(request.request_id, SCORES, MODEL_FP, 0.001, 0.002)
    assert worker.calls.count("admit") == len(worker.scored)
    assert "dispatch" in worker.calls


def _assert_idle(worker):
    assert worker.calls == worker.scored == []
    assert worker.starts.empty()
    assert worker.server.pending_count == worker.server.inflight_count == 0
    assert worker.server.live_operations() == ()


def _raw_bytes(root, method, path, body=b"", *, headers=(), owner=None):
    if owner is None:
        owner = f"uid:{os.getuid()}"
    frame = (
        f"{method} {path} HTTP/1.1\r\nRerank-Owner: {owner}\r\n"
        f"Content-Length: {len(body)}\r\n"
    ).encode("ascii") + b"".join(line + b"\r\n" for line in headers) + b"\r\n" + body
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
        conn.settimeout(3)
        conn.connect(str(root / local.RERANK_SOCKET_NAME))
        conn.sendall(frame)
        chunks = []
        while chunk := conn.recv(4096):
            chunks.append(chunk)
    head, payload = b"".join(chunks).split(b"\r\n\r\n", 1)
    return int(head.split(b" ", 2)[1]), payload


def _raw(root, method, path, body=b"", **kwargs):
    status, payload = _raw_bytes(root, method, path, body, **kwargs)
    return status, json.loads(payload)


def _watch_frames(monkeypatch, client):
    frames = []
    real_send = client._send_all

    def send(conn, payload, end):
        frames.append(payload.split(b"\r\n\r\n", 1))
        real_send(conn, payload, end)

    monkeypatch.setattr(client, "_send_all", send)
    return frames


@pytest.mark.parametrize("recheck", [True, False], ids=["before-recheck", "after-good-get"])
def test_warm_replacement_refuses_without_admission(root, monkeypatch, recheck):
    client = _client(root, require_listener_continuity=True)
    frames = _watch_frames(monkeypatch, client)
    initial_request = request_for("original")
    with _listener(root) as original:
        original_path = original.server.socket_path
        assert client.readiness() == WARMED
        assert client._readiness_fixed_end(time.monotonic() + 3) == WARMED
        _score(original, client, initial_request)
        assert client.readiness() == WARMED
        status, original_readiness = _raw(root, "GET", CHECKED_GET)
        assert status == 200
        first = original_readiness["listener_lifetime"]
        assert re.fullmatch(r"[0-9a-f]{32}", first)
        assert first not in repr(client) and first not in repr(original.server)
        assert first not in repr(WARMED)
        assert [head.split(b"\r\n", 1)[0] for head, _ in frames] == [
            b"GET /internal/v1/checked-readiness HTTP/1.1",
            b"GET /internal/v1/checked-readiness HTTP/1.1",
            b"POST /internal/v1/checked-rerank HTTP/1.1",
            b"GET /internal/v1/checked-readiness HTTP/1.1",
        ]
        head, body = frames[2]
        assert head.split(b"\r\n").count(f"Rerank-Lifetime: {first}".encode()) == 1
        assert body == encode_request(initial_request)
    frames.clear()

    with _listener(root) as replacement:
        assert replacement.server.socket_path == original_path
        status, replacement_readiness = _raw(root, "GET", CHECKED_GET)
        assert status == 200
        second = replacement_readiness.pop("listener_lifetime")
        assert re.fullmatch(r"[0-9a-f]{32}", second) and second != first
        assert replacement_readiness == {
            key: value for key, value in original_readiness.items() if key != "listener_lifetime"
        }
        assert _raw(root, "GET", LEGACY_GET) == (200, replacement_readiness)
        if recheck:
            with pytest.raises(RerankTransportRefusal, match="^identity mismatch$") as exc:
                client._readiness_fixed_end(time.monotonic() + 3)
            assert type(exc.value) is RerankTransportRefusal
        stale_request = request_for("replacement")
        with pytest.raises(local._RerankWorkerListenerChanged, match="^identity mismatch$") as exc:
            client.rerank(stale_request)
        assert exc.value.reason == "identity mismatch"
        _assert_idle(replacement)
        assert len(frames) == (2 if recheck else 1)
        head, body = frames[-1]
        assert head.startswith(b"POST /internal/v1/checked-rerank HTTP/1.1\r\n")
        assert f"Rerank-Lifetime: {first}".encode() in head.split(b"\r\n")
        assert body == encode_request(stale_request)
        with pytest.raises(RerankTransportRefusal, match="^identity mismatch$") as exc:
            client.readiness()
        assert type(exc.value) is RerankTransportRefusal
        _assert_idle(replacement)

        fresh = _client(root, require_listener_continuity=True)
        assert fresh.readiness() == WARMED
        _score(replacement, fresh, stale_request)
        fresh.close()
    client.close()


def test_running_and_unbound_scoring_have_no_exchange(root, monkeypatch):
    client = _client(root, require_listener_continuity=True)
    frames = _watch_frames(monkeypatch, client)
    request = request_for("when-warm")
    with _listener(root, warmed=False) as worker:
        with pytest.raises(RerankTransportRefusal, match="^admission refused$"):
            client.rerank(request)
        assert frames == []
        assert client.readiness() == RerankReadiness("running", MODEL_FP, TOKENIZER_FP)
        with pytest.raises(RerankTransportRefusal, match="^admission refused$"):
            client.rerank(request)
        assert len(frames) == 1
        _assert_idle(worker)
        assert worker.server.warm()
        assert client._readiness_fixed_end(time.monotonic() + 3) == WARMED
        _score(worker, client, request)


@pytest.mark.parametrize("option", [None, 0, 1, "true"], ids=["none", "zero", "one", "string"])
def test_continuity_option_requires_exact_bool(root, option):
    with pytest.raises(RerankTransportError, match="^listener continuity refused$"):
        _client(root, require_listener_continuity=option)


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("missing", "malformed request"),
        ("duplicate", "malformed request"),
        ("empty", "malformed request"),
        ("uppercase", "malformed request"),
        ("non-ascii", "malformed request"),
        ("vertical-whitespace", "malformed request"),
        ("invalid-name", "malformed request"),
        ("short", "malformed request"),
        ("comma-list", "malformed request"),
        ("other", "identity mismatch"),
    ],
)
def test_checked_header_refusals_precede_admission(root, case, reason):
    with _listener(root) as worker:
        ready_status, readiness = _raw(root, "GET", CHECKED_GET)
        assert ready_status == 200
        marker = readiness["listener_lifetime"].encode("ascii")
        prefix = b"Rerank-Lifetime: "
        headers = {
            "missing": (),
            "duplicate": (prefix + marker, b"rErAnK-lIfEtImE: " + marker),
            "empty": (prefix,),
            "uppercase": (prefix + b"AB" * 16,),
            "non-ascii": (prefix + b"\xff" + marker[1:],),
            "vertical-whitespace": (prefix + b"\v" + marker,),
            "invalid-name": (b"Rerank-Lifetime : " + marker,),
            "short": (prefix + marker[1:],),
            "comma-list": (prefix + marker + b"," + marker,),
            "other": (prefix + (OTHER_MARKER if marker == MARKER.encode() else MARKER).encode(),),
        }[case]
        body = encode_request(request_for(case))
        response = _raw_bytes(root, "POST", CHECKED_POST, body, headers=headers)
        expected_status = 503 if case == "other" else 400
        assert response == (expected_status, f'{{"error":"{reason}"}}'.encode())
        _assert_idle(worker)


def test_checked_routes_preserve_owner_and_scoring_frame_controls(root, monkeypatch):
    with _listener(root) as worker:
        owner = f"uid:{os.getuid() + 1}"
        request = request_for("framed")
        assert _raw(root, "GET", CHECKED_GET, owner=owner) == (403, {"error": "owner mismatch"})
        status, observed = _raw(root, "GET", CHECKED_GET)
        assert status == 200
        marker = observed["listener_lifetime"].encode("ascii")
        headers = (b"Rerank-Lifetime: " + marker,)
        response = _raw(
            root, "POST", CHECKED_POST, encode_request(request), headers=headers, owner=owner
        )
        assert response == (403, {"error": "owner mismatch"})
        assert _raw(root, "POST", CHECKED_POST, b"{}", headers=headers) == (
            400, {"error": "malformed request"}
        )
        oversized = b"x" * (local.MAX_RAW_BYTES + 1)
        assert _raw(root, "POST", CHECKED_POST, oversized, headers=headers) == (
            400, {"error": "frame bound exceeded"},
        )
        stale = OTHER_MARKER if marker == MARKER.encode() else MARKER
        stale_headers = (f"Rerank-Lifetime: {stale}".encode(),)
        assert _raw_bytes(root, "POST", CHECKED_POST, b"{}", headers=stale_headers) == (
            400, IDENTITY_MISMATCH,
        )
        wrong_model = replace(request, model_fingerprint=OTHER_FP)
        assert _raw_bytes(root, "POST", LEGACY_POST, encode_request(wrong_model)) == (
            400, IDENTITY_MISMATCH,
        )
        for checked_headers in (headers, stale_headers):
            assert _raw_bytes(
                root, "POST", CHECKED_POST, encode_request(wrong_model), headers=checked_headers,
            ) == (400, IDENTITY_MISMATCH)
        _assert_idle(worker)

        legacy = _client(root)
        frames = _watch_frames(monkeypatch, legacy)
        assert legacy.readiness() == WARMED
        _score(worker, legacy, request)
        head, body = frames[-1]
        assert head.startswith(f"POST {LEGACY_POST} HTTP/1.1\r\n".encode())
        assert b"Rerank-Lifetime" not in head
        assert body == encode_request(request)


def _readiness_payload(marker=MARKER, **changes):
    return json.dumps({
        "status": "warmed",
        "model_fingerprint": MODEL_FP,
        "tokenizer_fingerprint": TOKENIZER_FP,
        "listener_lifetime": marker,
    } | changes).encode("ascii")


def _legacy_readiness_payload():
    reply = json.loads(_readiness_payload())
    del reply["listener_lifetime"]
    return json.dumps(reply).encode("ascii")


def _executed_payload(request_id):
    return json.dumps({
        "status": "executed",
        "request_id": request_id,
        "scores": SCORES,
        "model_fingerprint": MODEL_FP,
        "queue_seconds": 0.001,
        "compute_seconds": 0.002,
    }).encode("ascii")


@pytest.mark.parametrize(
    ("operation", "status", "reply", "error", "reason"),
    [
        pytest.param("score", 400, IDENTITY_MISMATCH, RerankTransportRefusal,
                     "identity mismatch", id="old-status"),
        pytest.param("score", 409, IDENTITY_MISMATCH, RerankTransportRefusal,
                     "identity mismatch", id="other-status"),
        pytest.param("score", 200, IDENTITY_MISMATCH, RerankWireError,
                     None, id="success-status"),
        pytest.param("score", 503, b'{"error": "identity mismatch"}', RerankTransportRefusal,
                     "identity mismatch", id="noncanonical-json"),
        pytest.param("score", 503, IDENTITY_MISMATCH + b"\n", RerankTransportRefusal,
                     "identity mismatch", id="trailing-newline"),
        pytest.param("score", 503, b'{"error":"identity mismatch","extra":0}',
                     RerankTransportRefusal, "identity mismatch", id="extra-field"),
        pytest.param("score", 503, b'{"error":"identity mismatch","error":"identity mismatch"}',
                     RerankTransportRefusal, "reply interrupted", id="duplicate-field"),
        pytest.param("score", 503, b'{"error":"worker closed"}', RerankTransportRefusal,
                     "worker closed", id="other-refusal"),
        pytest.param("checked-readiness", 503, IDENTITY_MISMATCH, RerankTransportRefusal,
                     "identity mismatch", id="checked-readiness"),
        pytest.param("legacy-score", 503, IDENTITY_MISMATCH, RerankTransportRefusal,
                     "identity mismatch", id="legacy-scoring"),
        pytest.param("unbound-frame", 503, IDENTITY_MISMATCH, RerankTransportRefusal,
                     "identity mismatch", id="missing-binding"),
    ],
)
def test_listener_change_signal_requires_exact_scoring_response(
    root, monkeypatch, operation, status, reply, error, reason,
):
    client = _client(root, require_listener_continuity=operation != "legacy-score")
    request = request_for("reply-controls")
    calls = []
    marker = None

    def exchange(method, path, body, limit, end, *, listener_lifetime=None):
        calls.append((method, path, listener_lifetime))
        return status, reply

    if operation in ("score", "checked-readiness"):
        with _listener(root) as worker:
            assert client.readiness() == WARMED
            _, ready = _raw(root, "GET", CHECKED_GET)
            marker = ready["listener_lifetime"]
            _assert_idle(worker)
    monkeypatch.setattr(client, "_socket_exchange", exchange)
    with pytest.raises(error) as exc:
        if operation == "checked-readiness":
            client.readiness()
        elif operation == "unbound-frame":
            client._exchange("POST", CHECKED_POST, encode_request(request), 1024,
                             time.monotonic() + 3)
        else:
            client.rerank(request)
    assert type(exc.value) is error
    if reason is not None:
        assert exc.value.reason == reason
    expected = {
        "score": ("POST", CHECKED_POST),
        "checked-readiness": ("GET", CHECKED_GET),
        "legacy-score": ("POST", LEGACY_POST),
        "unbound-frame": ("POST", CHECKED_POST),
    }
    assert calls == [(*expected[operation], marker if operation == "score" else None)]


def test_changed_listener_refusal_respects_original_end(root, monkeypatch):
    client = _client(root, require_listener_continuity=True)
    clock = SimpleNamespace(value=10.0)
    monkeypatch.setattr(local, "time", SimpleNamespace(monotonic=lambda: clock.value))
    calls = []

    def exchange(method, path, body, limit, end, *, listener_lifetime=None):
        calls.append((method, path, end, listener_lifetime))
        if method == "GET":
            return 200, _readiness_payload()
        clock.value = end
        return 503, IDENTITY_MISMATCH

    monkeypatch.setattr(client, "_socket_exchange", exchange)
    assert client._readiness_fixed_end(11.0) == WARMED
    with pytest.raises(RerankTransportRefusal, match="^deadline exceeded$") as exc:
        client.rerank(request_for("expired-refusal"), operation_end=11.0)
    assert type(exc.value) is RerankTransportRefusal
    assert calls == [("GET", CHECKED_GET, 11.0, None), ("POST", CHECKED_POST, 11.0, MARKER)]


@pytest.mark.parametrize(
    ("observed", "refusal", "expected"),
    [
        (True, local._RerankWorkerListenerChanged(), query._RetainedRerankWorkerUnavailable),
        (False, local._RerankWorkerListenerChanged(), local._RerankWorkerListenerChanged),
        (True, RerankTransportRefusal("identity mismatch"), RerankTransportRefusal),
        (True, RerankTransportRefusal("worker closed"), RerankTransportRefusal),
    ],
    ids=["observed-change", "ordinary-change", "same-word", "other-refusal"],
)
def test_retained_dispatch_translates_only_the_observed_change(
    root, monkeypatch, observed, refusal, expected,
):
    client = _client(root, require_listener_continuity=True)
    request = request_for("dispatch")
    end = time.monotonic() + 3
    calls = []

    def rerank(wire, operation_end):
        calls.append((wire, operation_end))
        raise refusal

    monkeypatch.setattr(client, "rerank", rerank)
    monkeypatch.setattr(query, "_check_retained_rerank_bound_facts", lambda *args: None)
    composition = query.RetainedRerankComposition(
        definition=None, runtime=None, limit=1, request_id=request.request_id,
        model_fingerprint=MODEL_FP, artifact_sha256=None, client=client,
        profile=None, worker=WARMED,
    )
    controls = query._normal_rerank_controls(composition, observe_worker_unavailable=observed)
    with pytest.raises(expected) as exc:
        controls.dispatch(request, end)
    assert type(exc.value) is expected
    if expected is not query._RetainedRerankWorkerUnavailable:
        assert exc.value is refusal
    assert calls == [(request, end)]


@pytest.mark.parametrize(
    ("response", "reason"),
    [
        pytest.param(_legacy_readiness_payload(), "reply interrupted", id="missing-marker"),
        pytest.param(
            _readiness_payload()[:-1] + b',"listener_lifetime":"duplicate"}',
            "reply interrupted", id="duplicate-marker",
        ),
        pytest.param(_readiness_payload(unexpected="extra"), "reply interrupted", id="extra-key"),
        pytest.param(_readiness_payload(33), "reply interrupted", id="non-string"),
        pytest.param(_readiness_payload("AB" * 16), "reply interrupted", id="uppercase"),
        pytest.param(_readiness_payload(MARKER + "\n"), "reply interrupted", id="trailing-newline"),
        pytest.param(
            _readiness_payload(model_fingerprint=OTHER_FP), "identity mismatch", id="model",
        ),
        pytest.param(
            _readiness_payload(tokenizer_fingerprint=OTHER_FP), "identity mismatch", id="tokenizer",
        ),
    ],
)
def test_malformed_checked_observations_do_not_bind(root, monkeypatch, response, reason):
    calls = []

    def exchange(method, path, body, limit, end):
        calls.append((method, path, body))
        return 200, response

    client = _client(root, require_listener_continuity=True)
    monkeypatch.setattr(client, "_socket_exchange", exchange)
    with pytest.raises(RerankTransportRefusal, match=f"^{reason}$"):
        client.readiness()
    with pytest.raises(RerankTransportRefusal, match="^admission refused$"):
        client.rerank(request_for("unbound"))
    assert calls == [("GET", CHECKED_GET, b"")]


def test_older_peer_does_not_trigger_fallback(root, monkeypatch):
    client = _client(root, require_listener_continuity=True)
    calls = []
    request = request_for("older")

    def exchange(method, path, body, limit, end, *, listener_lifetime=None):
        calls.append((method, path, listener_lifetime))
        if path == LEGACY_GET:
            return 200, _legacy_readiness_payload()
        if path == LEGACY_POST:
            return 200, _executed_payload(request.request_id)
        return 404, b'{"error":"route unknown"}'

    with _listener(root) as worker:
        assert client.readiness() == WARMED
        status, readiness = _raw(root, "GET", CHECKED_GET)
        assert status == 200
        marker = readiness["listener_lifetime"]
        _assert_idle(worker)

    monkeypatch.setattr(client, "_socket_exchange", exchange)
    for observe in (client.readiness, lambda: client._readiness_fixed_end(time.monotonic() + 3)):
        with pytest.raises(RerankTransportRefusal, match="^route unknown$"):
            observe()
    with pytest.raises(RerankTransportRefusal, match="^route unknown$"):
        client.rerank(request)
    assert calls == [("GET", CHECKED_GET, None)] * 2 + [("POST", CHECKED_POST, marker)]


@pytest.mark.parametrize("second", [MARKER, OTHER_MARKER], ids=["same-marker", "different-marker"])
def test_concurrent_first_warm_observations_keep_one_binding(root, monkeypatch, second):
    client = _client(root, require_listener_continuity=True)
    barrier = Barrier(2)
    observation = thread_local()
    sent = []
    request = request_for("after-concurrent")

    def exchange(method, path, body, limit, end, *, listener_lifetime=None):
        if (method, path) == ("GET", CHECKED_GET):
            barrier.wait(timeout=3)
            return 200, _readiness_payload(observation.marker)
        sent.append((method, path, body, listener_lifetime))
        return 200, _executed_payload(request.request_id)

    monkeypatch.setattr(client, "_socket_exchange", exchange)

    def observe(marker, readiness):
        observation.marker = marker
        return readiness()

    winners = []
    end = time.monotonic() + 5
    with ThreadPoolExecutor(2) as pool:
        futures = (
            (MARKER, pool.submit(observe, MARKER, client.readiness)),
            (second, pool.submit(observe, second, lambda: client._readiness_fixed_end(end))),
        )
        for marker, future in futures:
            try:
                assert future.result(timeout=5) == WARMED
            except RerankTransportRefusal as exc:
                assert exc.reason == "identity mismatch"
            else:
                winners.append(marker)
    assert len(winners) == (2 if second == MARKER else 1)
    assert client.rerank(request).scores == SCORES
    assert len(sent) == 1
    method, path, body, winner = sent[0]
    assert (method, path, body) == ("POST", CHECKED_POST, encode_request(request))
    assert winner == winners[0]

    for marker in (winner, OTHER_MARKER if winner == MARKER else MARKER, winner):
        monkeypatch.setattr(
            client, "_socket_exchange", lambda *args: (200, _readiness_payload(marker))
        )
        if marker == winner:
            assert client.readiness() == WARMED
        else:
            with pytest.raises(RerankTransportRefusal, match="^identity mismatch$"):
                client.readiness()


def test_checked_exchange_clips_each_phase_and_checks_release(root, monkeypatch):
    client = _client(root, deadline_seconds=4, require_listener_continuity=True)
    request = request_for("clipped", deadline=2)
    clock = SimpleNamespace(value=10.0)
    monkeypatch.setattr(local, "time", SimpleNamespace(monotonic=lambda: clock.value))
    opened = []

    class ScriptedSocket:
        def __init__(self, family, kind):
            assert (family, kind) == (socket.AF_UNIX, socket.SOCK_STREAM)
            self.timeouts = []
            self.closed = False
            self.body = None
            opened.append(self)

        def settimeout(self, value):
            self.timeouts.append(value)

        def connect(self, path):
            assert path == str(root / local.RERANK_SOCKET_NAME)
            clock.value += 0.125

        def sendall(self, frame):
            self.frame = frame
            if frame.startswith(f"GET {CHECKED_GET} ".encode()):
                body = _readiness_payload()
            else:
                assert frame.startswith(f"POST {CHECKED_POST} ".encode())
                assert f"Rerank-Lifetime: {MARKER}\r\n".encode() in frame
                assert frame.split(b"\r\n\r\n", 1)[1] == encode_request(request)
                body = _executed_payload(request.request_id)
            self.head = f"HTTP/1.1 200 OK\r\nContent-Length: {len(body)}\r\n\r\n".encode()
            self.body = body
            clock.value += 0.125

        def recv(self, size):
            clock.value += 0.125
            if self.head:
                head, self.head = self.head, b""
                return head
            body, self.body = self.body, b""
            return body

        def close(self):
            self.closed = True

    monkeypatch.setattr(
        local, "socket",
        SimpleNamespace(AF_UNIX=socket.AF_UNIX, SOCK_STREAM=socket.SOCK_STREAM,
                        socket=ScriptedSocket, timeout=socket.timeout),
    )
    with pytest.raises(RerankTransportRefusal, match="^deadline exceeded$"):
        client._readiness_fixed_end(10.0)
    assert opened == []

    original_readiness = client._readiness_value

    def late_readiness(raw):
        value = original_readiness(raw)
        clock.value = 11.0
        return value

    with monkeypatch.context() as patch:
        patch.setattr(client, "_readiness_value", late_readiness)
        with pytest.raises(RerankTransportRefusal, match="^deadline exceeded$"):
            client._readiness_fixed_end(11.0)
    with pytest.raises(RerankTransportRefusal, match="^admission refused$"):
        client.rerank(request)
    assert len(opened) == 1
    assert opened[0].closed and opened[0].timeouts == [1, 0.875, 0.75, 0.625]

    assert client._readiness_fixed_end(20.0) == WARMED
    assert opened[1].closed and opened[1].timeouts == [4, 3.875, 3.75, 3.625]
    orig_decode = local.decode_response

    def late_score(raw, wire):
        value = orig_decode(raw, wire)
        clock.value = 12.5
        return value

    with monkeypatch.context() as patch:
        patch.setattr(local, "decode_response", late_score)
        with pytest.raises(RerankTransportRefusal, match="^deadline exceeded$"):
            client.rerank(request, operation_end=12.5)
    assert len(opened) == 3
    assert opened[2].closed and opened[2].timeouts == [1, 0.875, 0.75, 0.625]


def test_checked_score_keeps_exact_reply_correlation(root, monkeypatch):
    client = _client(root, require_listener_continuity=True)
    calls = []

    def exchange(method, path, body, limit, end, *, listener_lifetime=None):
        calls.append((method, path, listener_lifetime))
        if method == "GET":
            return 200, _readiness_payload()
        return 200, _executed_payload("another-request")

    monkeypatch.setattr(client, "_socket_exchange", exchange)
    assert client.readiness() == WARMED
    with pytest.raises(RerankWireError):
        client.rerank(request_for("expected-request"))
    assert calls == [("GET", CHECKED_GET, None), ("POST", CHECKED_POST, MARKER)]


@pytest.mark.parametrize("operation", ["readiness", "score"])
@pytest.mark.parametrize("contention", ["held-through-end", "acquired-at-end"])
def test_lifetime_lock_respects_original_end(root, monkeypatch, operation, contention):
    """The contention tests observe the remaining budget and subsequent recovery."""
    client = _client(root, require_listener_continuity=True)
    request = request_for("contended")
    clock = SimpleNamespace(value=10.0)
    end = 10.03125
    monkeypatch.setattr(local, "time", SimpleNamespace(monotonic=lambda: clock.value))
    marker = MARKER
    exchanges = []
    encoded = []
    waits = []
    owned = Lock()

    def exchange(method, path, body, limit, end, *, listener_lifetime=None):
        exchanges.append((method, path, listener_lifetime))
        if method == "GET":
            return 200, _readiness_payload(marker)
        return 200, _executed_payload(request.request_id)

    def encode(wire):
        encoded.append(wire)
        return encode_request(wire)

    class ObservedLock:
        def acquire(self, *, timeout):
            waits.append(timeout)
            acquired = owned.acquire(timeout=timeout)
            if acquired and contention == "acquired-at-end" and len(waits) == 1:
                clock.value = end
            return acquired

        def release(self):
            owned.release()

    monkeypatch.setattr(client, "_socket_exchange", exchange)
    monkeypatch.setattr(local, "encode_request", encode)
    if operation == "score":
        assert client.readiness() == WARMED
    exchanges.clear()
    monkeypatch.setattr(client, "_lifetime_lock", ObservedLock())

    with ThreadPoolExecutor(1) as pool:
        if contention == "held-through-end":
            assert owned.acquire(blocking=False)
        try:
            if operation == "readiness":
                future = pool.submit(client._readiness_fixed_end, end)
            else:
                future = pool.submit(client.rerank, request, operation_end=end)
            with pytest.raises(RerankTransportRefusal, match="^deadline exceeded$"):
                future.result(timeout=3)
        finally:
            if contention == "held-through-end":
                owned.release()

    assert waits == [0.03125]
    assert not owned.locked()
    assert encoded == []
    clock.value = 11.0
    if operation == "readiness":
        assert exchanges == [("GET", CHECKED_GET, None)]
        marker = OTHER_MARKER
        assert client.readiness() == WARMED
    else:
        assert exchanges == []
    assert client.rerank(request).scores == SCORES
    assert exchanges[-1] == ("POST", CHECKED_POST, marker)
    assert encoded == [request]


def test_listener_marker_generation_fault_rolls_back_setup(root, monkeypatch):
    server = RerankLocalTransport(
        root, os.getuid(),
        SimpleNamespace(start=lambda work: None, cancel=lambda work: None,
                        warm=lambda: None, stop=lambda: None),
        model_fingerprint=MODEL_FP, tokenizer_fingerprint=TOKENIZER_FP, clock=time.monotonic,
    )
    closed = []
    original_close = server._quiet_close

    def observe_close(listener):
        original_close(listener)
        closed.append(listener.fileno())

    def unavailable(size):
        assert size == 16 and server.socket_path.is_socket()
        raise OSError("synthetic marker generation fault")

    try:
        with monkeypatch.context() as patch:
            patch.setattr(local.secrets, "token_hex", unavailable)
            patch.setattr(server, "_quiet_close", observe_close)
            with pytest.raises(RerankTransportError, match="^stale socket$") as exc:
                server.open()
        assert exc.value.__suppress_context__
        assert closed == [-1]
        assert not server.socket_path.exists()
        assert server.connections == server.owned_threads == 0
        assert server.open() is server
        assert server.warm()
        client = _client(root, require_listener_continuity=True)
        assert client.readiness() == WARMED
    finally:
        assert server.close()
        assert not server.socket_path.exists()
        assert server.connections == server.owned_threads == 0
