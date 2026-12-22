"""Focused integration tests for the private local rerank transport.

Envelope (per the audited scope, 23.7 fixture layer): a 0700 tmp_path
private root owned by the single test uid, one real AF_UNIX socket bound
inside it by the transport under test, callers through the owned private
socket exchange (one socket per exchange, each blocking phase clipped to
the remaining budget of the single end), bounded deadlines everywhere,
SO_PEERCRED-verified peer assertions, a byte-identical unrelated local
control file before and after, and every socket file and accepted handle
released in finally.  All workers
are test-owned daemon threads answering from a controlled collaborator that
receives the exact nominal Request value (enriched with the admitted wire
request for the exact operation) at the transport boundary; no worker
process, model, device, download or network is involved.  RERANK-01
NOT_RUN; DHA NONE.

The suite runs inside the bounded address-space sandbox (1 GiB) on a
many-core host, where the default 8 MiB per-thread stack reservation and
the glibc one-arena-per-thread policy (64 MiB each) can exhaust the box
mid-suite; before any suite thread starts, the thread stack reservation is
shrunk and the concurrent glibc arenas are capped (a no-op where the
tunable is unavailable).  That is test environment hygiene only; it does
not change what the transport under test may do.

The first implementation proof is centered on the lifecycle causal
progression (requirement 1): process reachability versus warmed readiness
from the same collaborator, one exact bound finite round trip, distinct
connection and queue accounting, the start effect observing the immutable
admitted wire request through the exact operation binding, a scoped cancel
from a different connection for the same verified owner whose exact
per-admission operation is discovered through the bounded operations
route, the quiescent release, and the deterministic
removal of the socket and accepted handles at close.  The remaining focused
oracles cover the ownership and peer bindings (requirement 2), the frame
and reply bounds with one single wall-clock end across phased I/O
(requirement 3), the stale cancel that cannot hit a re-admitted operation
reusing the request ID, and the distinct readiness observations
(requirement 4).
"""

from __future__ import annotations

import hashlib
import json
import os
import queue
import socket
import stat
import threading
import time

import pytest

# Bounded address-space environment (see the envelope note above).
try:
    threading.stack_size(2 << 20)
except (ValueError, RuntimeError):
    pass
try:
    import ctypes

    ctypes.CDLL(None).mallopt(-8, 2)  # glibc M_ARENA_MAX: two arenas
except (OSError, AttributeError):
    pass

from slaif_raggedized_helper.rerank_local_transport import (
    RERANK_SOCKET_NAME,
    RERANK_PATH,
    RerankLocalClient,
    RerankLocalTransport,
    RerankTransportError,
    RerankTransportRefusal,
)
from slaif_raggedized_helper.rerank_request_ownership import Outcome, Refused
from slaif_raggedized_helper.rerank_wire import (
    MAX_RAW_BYTES,
    RerankWireError,
    RerankWireExecuted,
    RerankWirePair,
    RerankWireRefusal,
    RerankWireRequest,
)

MODEL_FP = "sha256:" + "11" * 32
TOKENIZER_FP = "sha256:" + "22" * 32
OTHER_FP = "sha256:" + "33" * 32
UID = os.getuid()
OWNER = f"uid:{UID}"


def _wait(predicate, timeout: float = 5.0, interval: float = 0.005) -> bool:
    """Bounded poll; the predicate must be side-effect free."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if predicate():
            return True
        time.sleep(interval)
    return predicate()


def _wire_request(request_id: str, deadline: float = 10.0, pairs=None) -> RerankWireRequest:
    if pairs is None:
        pairs = [("p1", "alpha query", "one passage"), ("p2", "beta query", "two passage")]
    return RerankWireRequest(
        request_id=request_id,
        model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=TOKENIZER_FP,
        deadline_seconds=deadline,
        pairs=tuple(RerankWirePair(pid, query, passage) for pid, query, passage in pairs),
    )


class ControlledCollaborator:
    """The controlled worker stand-in on the ownership nominal contract.

    start(work) and cancel(work) receive the transport-boundary handle:
    the exact nominal Request value (owner, request ID, one deadline, the
    immutable per-admission operation) plus the admitted wire request for
    the exact operation.  The start effect is only the accept: it records
    the work and returns, and the ownership component acknowledges the
    start right after the effect returns.  Each accepted operation then
    runs in one bounded daemon worker thread spawned from the persistent
    runner (never from inside the start effect, where a fast delivery
    would still land on the unacknowledged start and be refused as
    busy): the worker computes deterministic finite scores from the
    admitted wire values and delivers them through
    transport.submit_result, reporting quiescence through
    transport.stop_ack once the exact work has stopped.
    """

    def __init__(self, holder: dict) -> None:
        self.holder = holder
        self.lock = threading.Lock()
        self.starts = []
        self.cancelled = []
        self.warm_calls = 0
        self.warm_failures = 0
        self.stop_calls = 0
        self.finish_outcomes = []
        self.worker_gate = threading.Event()
        self.worker_hold = 2.0
        self.worker_delay = 0.0
        self.block_workers = False
        self.deliver_non_finite = False
        self.worker_crash = False
        self._work_queue = queue.Queue()
        threading.Thread(target=self._runner, daemon=True).start()

    def _runner(self) -> None:
        # Accept-then-run: the worker thread for one accepted operation is
        # spawned here, after the start effect returned and the ownership
        # component acknowledged the start, never inside the start effect.
        while True:
            work = self._work_queue.get()
            time.sleep(0)  # one cooperative yield past the start ack
            threading.Thread(target=self._worker, args=(work,), daemon=True).start()

    def transport(self) -> RerankLocalTransport:
        return self.holder["transport"]

    def start(self, work) -> None:
        with self.lock:
            self.starts.append(work)
        self._work_queue.put(work)

    def _worker(self, work) -> None:
        request = work.request
        try:
            self._run_admitted_work(work)
        except RerankTransportError as exc:
            # A content-safe transport refusal at delivery (e.g. a
            # non-finite score): recorded, then quiesce.
            with self.lock:
                self.finish_outcomes.append(str(exc))
            self._quiesce(request)
        except Exception:
            # Abnormal termination: the exact work stopped without
            # delivery; report it to the owner through the transport
            # boundary, then quiesce.
            outcome = self.transport().abnormal(request.operation)
            with self.lock:
                self.finish_outcomes.append(outcome)
            self._quiesce(request)
    def _run_admitted_work(self, work) -> None:
        request = work.request
        if self.worker_delay:
            time.sleep(self.worker_delay)
        if self.worker_crash:
            # Crash after the start is acknowledged, so the abnormal
            # termination lands on the RUNNING operation.
            for _ in range(200):
                if self.transport().state(request.operation) == "running":
                    break
                time.sleep(0.01)
            raise RuntimeError("controlled worker crash")
        if self.block_workers and not self.worker_gate.wait(self.worker_hold):
            self._quiesce(request)
            return
        wire = work.wire
        if wire is None:
            self._quiesce(request)
            return
        if self.deliver_non_finite:
            scores = {pair.pair_id: float("inf") for pair in wire.pairs}
        else:
            scores = {pair.pair_id: 0.25 * (index + 1) for index, pair in enumerate(wire.pairs)}
        outcome = self.transport().submit_result(request.operation, scores, 0.001, 0.002)
        with self.lock:
            self.finish_outcomes.append(outcome)
        if not isinstance(outcome, Outcome):
            # The exact work stopped without delivery; report quiescence
            # once the operation has actually settled (it may still be
            # RUNNING before its deadline expires).
            self._quiesce(request)

    def _quiesce(self, request) -> None:
        for _ in range(200):
            outcome = self.transport().stop_ack(request.operation)
            if outcome is None or getattr(outcome, "reason", None) == "terminal":
                return
            time.sleep(0.01)

    def cancel(self, work) -> None:
        with self.lock:
            self.cancelled.append(work)
        # In-process stand-in for worker quiescence: the exact work stops.
        self.transport().stop_ack(work.operation)

    def warm(self) -> None:
        with self.lock:
            self.warm_calls += 1
            fail = self.warm_failures > 0
            if fail:
                self.warm_failures -= 1
        if fail:
            raise RuntimeError("warm failure")

    def stop(self) -> None:
        with self.lock:
            self.stop_calls += 1


def _root(tmp_path, name: str = "private"):
    root = tmp_path / name
    root.mkdir(mode=0o700)
    os.chmod(root, 0o700)
    return root


def _open(root, collaborator, **kwargs) -> RerankLocalTransport:
    transport = RerankLocalTransport(
        root,
        UID,
        collaborator,
        model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=TOKENIZER_FP,
        clock=time.monotonic,
        **kwargs,
    )
    transport.open()
    return transport


def _client(root, **kwargs) -> RerankLocalClient:
    kwargs.setdefault("expected_model_fingerprint", MODEL_FP)
    kwargs.setdefault("expected_tokenizer_fingerprint", TOKENIZER_FP)
    kwargs.setdefault("deadline_seconds", 15.0)
    return RerankLocalClient(root, **kwargs)


def _request_thread(client, wire, out: list) -> threading.Thread:
    def run() -> None:
        try:
            out.append(("ok", client.rerank(wire)))
        except Exception as exc:  # recorded and asserted; never re-raised
            out.append(("error", exc))

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return thread


def _close_all(clients, transport, root) -> None:
    for owned in clients:
        owned.close()
    if (root / RERANK_SOCKET_NAME).exists():
        transport.close()


def test_lifecycle_causal_progression(tmp_path):
    """Requirement 1: one causal progression over the real owned socket."""
    root = _root(tmp_path)
    control = tmp_path / "unrelated.bin"
    control.write_bytes(b"unrelated-local-state-012")
    control_before = hashlib.sha256(control.read_bytes()).hexdigest()

    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = _open(root, collaborator)
    holder["transport"] = transport
    client = _client(root)
    clients = [client]
    try:
        # An active listener alone establishes process reachability,
        # not readiness: the same collaborator is not yet warmed.
        assert client.readiness().status == "running"
        assert transport.status == "running"
        assert transport.readiness() is False
        assert collaborator.warm_calls == 0

        # The healthy warm transition is exposed from the same collaborator.
        assert transport.warm() is True
        assert collaborator.warm_calls == 1
        assert client.readiness().status == "warmed"
        assert transport.readiness() is True

        # One admitted request round-trips with its exact bound.
        wire1 = _wire_request("req-life-1")
        executed = client.rerank(wire1)
        assert type(executed) is RerankWireExecuted
        assert executed.request_id == "req-life-1"
        assert executed.scores == {"p1": 0.25, "p2": 0.5}
        assert executed.model_fingerprint == MODEL_FP
        assert executed.queue_seconds == 0.001
        assert executed.compute_seconds == 0.002
        assert "req-life-1" in transport.results(OWNER)

        # The controlled start effect observed the immutable admitted wire
        # request bound to the exact operation: original query and ordered
        # passage values.
        work1 = collaborator.starts[0]
        assert work1.request.request_id == "req-life-1"
        assert work1.wire is not None
        assert work1.wire.request_id == "req-life-1"
        assert work1.wire.model_fingerprint == MODEL_FP
        assert work1.wire.pairs[0] == RerankWirePair("p1", "alpha query", "one passage")
        assert work1.wire.pairs[1] == RerankWirePair("p2", "beta query", "two passage")
        assert [pair.pair_id for pair in work1.wire.pairs] == ["p1", "p2"]

        # A second request is admitted and in flight; connection and queue
        # accounting are both observable and distinct.
        collaborator.block_workers = True
        wire2 = _wire_request("req-life-2")
        inflight_client = _client(root)
        clients.append(inflight_client)
        second = []
        thread2 = _request_thread(inflight_client, wire2, second)
        assert _wait(lambda: transport.inflight_count == 1)
        assert transport.connections >= 1
        assert transport.pending_count == 0
        assert transport.queue == ()

        # A different connection cancels for the same verified owner,
        # bound to the exact per-admission operation observed by the
        # controlled start effect.
        assert _wait(lambda: len(collaborator.starts) == 2)
        work2 = collaborator.starts[1]
        assert work2.request.request_id == "req-life-2"
        canceller = _client(root)
        clients.append(canceller)
        # The canceller discovers the exact in-flight cancellation
        # identity through the wire route (cross-checked against the
        # operation observed by the controlled start effect): the
        # discovered map is operation -> request ID, so the operation
        # whose discovered request ID matches is the exact identity.
        discovered = canceller.live_operations()
        assert discovered == {work2.operation: "req-life-2"}
        discovered_op = next(
            operation for operation, request_id in discovered.items() if request_id == "req-life-2"
        )
        assert discovered_op == work2.operation
        canceller.cancel(discovered[discovered_op], discovered_op)
        assert _wait(lambda: transport.inflight_count == 0)
        assert len(collaborator.cancelled) == 1
        assert collaborator.cancelled[0].operation == work2.operation
        assert collaborator.cancelled[0].wire is not None
        assert collaborator.cancelled[0].wire.request_id == "req-life-2"

        # The original connection observes the distinct bounded typed
        # transport refusal for the scoped cancellation (not the wire
        # "reranker unavailable" word, which the next normal composition
        # might otherwise degrade into an RRF fallback); the quiescent
        # release and the single terminal outcome are preserved, and the
        # refusal carries no output.
        assert _wait(lambda: second)
        thread2.join(5.0)
        assert second[0][0] == "error"
        refusal = second[0][1]
        assert type(refusal) is RerankTransportRefusal
        assert refusal.reason == "operation cancelled"
        assert "req-life-2" not in transport.results(OWNER)

        # Close removes the socket file and the accepted handles
        # deterministically; the collaborator stop settles exactly once.
        assert transport.close() is True
        assert transport.close() is True
        assert transport.status == "closed"
        assert transport.readiness() is False
        assert transport.connections == 0
        assert transport.pending_count == 0
        assert transport.inflight_count == 0
        assert transport.owned_threads == 0
        assert not (root / RERANK_SOCKET_NAME).exists()
        assert collaborator.stop_calls == 1
    finally:
        _close_all(clients, transport, root)
    assert hashlib.sha256(control.read_bytes()).hexdigest() == control_before


def test_declared_owner_refusal_oracle(tmp_path):
    """Requirement 2: the verified owner identity is never the payload."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = _open(root, collaborator)
    holder["transport"] = transport
    client_a = _client(root)
    client_b = _client(root, declared_owner=f"uid:{UID + 41}")
    clients = [client_a, client_b]
    try:
        assert transport.warm() is True

        # A live request admitted by the correct owner, held in flight.
        collaborator.block_workers = True
        wire_a = _wire_request("req-own-1")
        first = []
        thread_a = _request_thread(client_a, wire_a, first)
        assert _wait(lambda: transport.inflight_count == 1)

        # A mismatched declared owner refuses at the declaration level.
        with pytest.raises(RerankTransportRefusal) as exc:
            client_b.rerank(_wire_request("req-own-b"))
        assert exc.value.reason == "owner mismatch"
        with pytest.raises(RerankTransportRefusal) as exc:
            client_b.cancel("req-own-1", "op-0000000001")
        assert exc.value.reason == "owner mismatch"
        # The protected collaborator and the admitted work stay untouched.
        assert [w.request.request_id for w in collaborator.starts] == ["req-own-1"]
        assert collaborator.cancelled == []
        assert transport.inflight_count == 1
        assert transport.pending_count == 0

        # A peer identity supplied as body text alone confers no ownership:
        # the wrong declaration is refused before the body is parsed.
        body_wire = _wire_request(
            "req-own-body", pairs=[("p1", f"uid:{UID} claims ownership", "passage")]
        )
        with pytest.raises(RerankTransportRefusal) as exc:
            client_b.rerank(body_wire)
        assert exc.value.reason == "owner mismatch"
        assert [w.request.request_id for w in collaborator.starts] == ["req-own-1"]

        # Ownership comes from the verified peer, not the text: a correct
        # declaration with a foreign owner claim in the text still executes.
        collaborator.block_workers = False
        collaborator.worker_gate.set()
        text_wire = _wire_request(
            "req-own-text", pairs=[("p1", "uid:999999999 foreign claim", "passage")]
        )
        executed = client_a.rerank(text_wire)
        assert type(executed) is RerankWireExecuted
        assert executed.request_id == "req-own-text"
        assert _wait(lambda: first)
        thread_a.join(5.0)
        assert first[0][0] == "ok"
        assert type(first[0][1]) is RerankWireExecuted
        assert first[0][1].request_id == "req-own-1"
        assert collaborator.cancelled == []
        assert transport.close() is True
    finally:
        _close_all(clients, transport, root)


def test_verified_principal_refusal(tmp_path):
    """Requirement 2: a nonmatching verified principal refuses at the peer."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    # Deliberately mismatchable trusted principal: the real test uid is
    # refused at the SO_PEERCRED-verified level on every route.
    transport = RerankLocalTransport(
        root,
        UID + 7,
        collaborator,
        model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=TOKENIZER_FP,
        clock=time.monotonic,
    )
    holder["transport"] = transport
    transport.open()
    client = _client(root)
    clients = [client]
    try:
        # Independent proof of the exact server gate and the stable refusal
        # payload, kept apart from the delivery race: a raw connection that
        # reads before it writes anything.  The worker's pre-parse peer
        # check refuses this peer, so the fixed 403 frame is pushed before
        # any request byte is sent, and the kernel buffers the frame across
        # the server close; no client write is in flight to lose it.  The
        # owned bounded response primitives read the whole exchange under
        # one monotonic end.
        from slaif_raggedized_helper.rerank_local_transport import _ClientReader
        gate_end = time.monotonic() + 5.0
        raw = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        raw.settimeout(5.0)
        try:
            raw.connect(str(root / RERANK_SOCKET_NAME))
            reader = _ClientReader(raw, gate_end)
            status, content_length = client._read_status(reader)
            expected = b'{"error":"peer not verified"}'
            assert status == 403
            assert content_length == len(expected)
            assert reader.read_exact(content_length) == expected
        finally:
            raw.close()
        # The ordinary client routes can observe the fixed peer refusal
        # (the 403 frame arrives before the client write is torn down) or
        # the typed interrupted reply (the early gate closes while the
        # client write is in flight); the gate and payload proof above is
        # independent of that delivery race.
        allowed = {"peer not verified", "reply interrupted"}
        with pytest.raises(RerankTransportRefusal) as exc:
            client.readiness()
        assert exc.value.reason in allowed
        with pytest.raises(RerankTransportRefusal) as exc:
            client.rerank(_wire_request("req-peer-1"))
        assert exc.value.reason in allowed
        with pytest.raises(RerankTransportRefusal) as exc:
            client.cancel("req-peer-1", "op-0000000001")
        assert exc.value.reason in allowed
        assert collaborator.starts == []
        assert collaborator.cancelled == []
        assert transport.pending_count == 0
        assert transport.inflight_count == 0
        assert transport.close() is True
        assert transport.owned_threads == 0
        assert not (root / RERANK_SOCKET_NAME).exists()
    finally:
        _close_all(clients, transport, root)


def _big_executed_reply(request_id: str, pair_count: int) -> bytes:
    """A structurally valid executed reply with wide pair IDs (for the
    client-side reply-bound oracle)."""
    scores = {}
    for index in range(pair_count):
        prefix = f"p{index:03d}"
        pair_id = prefix + "x" * (128 - len(prefix))
        scores[pair_id] = 1.0
    return json.dumps(
        {
            "request_id": request_id,
            "status": "executed",
            "scores": scores,
            "model_fingerprint": MODEL_FP,
            "queue_seconds": 0.0,
            "compute_seconds": 0.0,
        },
        separators=(",", ":"),
        sort_keys=True,
    ).encode("ascii")


def test_framing_and_reply_oracles(tmp_path):
    """Requirement 3: frame bounds, correlation, reply bounds, expiry."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = _open(root, collaborator)
    holder["transport"] = transport
    client = _client(root)
    other = _client(root, expected_model_fingerprint=OTHER_FP)
    clients = [client, other]
    try:
        assert transport.warm() is True

        # (a) The total frame envelope is bounded before decode; the
        # collaborator is untouched by the refusal.
        status, body = client.raw_exchange(RERANK_PATH, b"0" * (MAX_RAW_BYTES + 1))
        assert status == 400
        assert json.loads(body) == {"error": "frame bound exceeded"}
        assert collaborator.starts == []
        assert transport.pending_count == 0
        assert transport.inflight_count == 0

        # (b) Duplicate decoded key refuses content-safe.
        duplicate = (
            b'{"request_id":"r1","request_id":"r1","model_fingerprint":"'
            + MODEL_FP.encode()
            + b'","tokenizer_fingerprint":"'
            + TOKENIZER_FP.encode()
            + b'","deadline_seconds":5,"pairs":[{"pair_id":"p1","query":"q",'
            b'"passage":"p"}]}'
        )
        status, body = client.raw_exchange(RERANK_PATH, duplicate)
        assert status == 400
        assert json.loads(body) == {"error": "malformed request"}

        # (c) An extra field refuses content-safe.
        extra = (
            b'{"request_id":"r1","model_fingerprint":"'
            + MODEL_FP.encode()
            + b'","tokenizer_fingerprint":"'
            + TOKENIZER_FP.encode()
            + b'","deadline_seconds":5,"device":"gpu","pairs":['
            b'{"pair_id":"p1","query":"q","passage":"p"}]}'
        )
        status, body = client.raw_exchange(RERANK_PATH, extra)
        assert status == 400
        assert json.loads(body) == {"error": "malformed request"}

        # (d) A bool in a number field refuses content-safe.
        bool_number = (
            b'{"request_id":"r1","model_fingerprint":"'
            + MODEL_FP.encode()
            + b'","tokenizer_fingerprint":"'
            + TOKENIZER_FP.encode()
            + b'","deadline_seconds":true,"pairs":[{"pair_id":"p1","query":"'
            b'q","passage":"p"}]}'
        )
        status, body = client.raw_exchange(RERANK_PATH, bool_number)
        assert status == 400
        assert json.loads(body) == {"error": "malformed request"}
        assert collaborator.starts == []

        # Direct header construction keeps strict sane framing: an
        # unsupported private path value (control byte, non-ASCII, or
        # unrooted) is a typed fixed-word refusal before I/O, with no
        # connection and no collaborator effect.
        for bad_path in (RERANK_PATH + "\r\nX-Injected: 1", "/" + "\u00e9" * 3, "no-root"):
            with pytest.raises(RerankTransportError) as exc:
                client.raw_exchange(bad_path, b"{}")
            assert "path refused" in str(exc.value)
        assert collaborator.starts == []

        # (e) The caller refuses a reply for a different admitted identity.
        crafted = json.dumps(
            {
                "request_id": "some-other-request",
                "status": "executed",
                "scores": {"p1": 1.0},
                "model_fingerprint": MODEL_FP,
                "queue_seconds": 0.0,
                "compute_seconds": 0.0,
            },
            separators=(",", ":"),
        ).encode("ascii")
        with pytest.raises(RerankWireError) as exc:
            client.verify_reply(crafted, _wire_request("this-request"))
        assert "reply for another request" in str(exc.value)

        # (f) A refused over-limit reply: the exact pair-count-derived
        # limit is applied to the received reply bytes.
        big_reply = _big_executed_reply("req-big", 512)
        small = _wire_request("req-small")
        with pytest.raises(RerankTransportRefusal) as exc:
            client.bound_reply(big_reply, small)
        assert exc.value.reason == "reply bound exceeded"

        # (g) A non-finite score refuses before the owner commits; the
        # terminal no-output operation then expires with no partial
        # reply.  The request's own deadline is the client's clipped
        # end, so the caller stops at that end with the content-free
        # deadline refusal (the server's deadline-ended reply would land
        # one tick after that same end on the connection side).
        wire_inf = _wire_request("req-exp-1", deadline=0.5)
        collaborator.deliver_non_finite = True
        inf_result = []
        thread_inf = _request_thread(client, wire_inf, inf_result)
        assert _wait(lambda: inf_result)
        thread_inf.join(5.0)
        assert inf_result[0][0] == "error"
        assert type(inf_result[0][1]) is RerankTransportRefusal
        assert inf_result[0][1].reason == "deadline exceeded"
        assert _wait(lambda: transport.inflight_count == 0)
        assert "non-finite score" in collaborator.finish_outcomes
        assert transport.results(OWNER) == {}
        collaborator.deliver_non_finite = False

        # (h) A late valid delivery is refused by the owner after expiry;
        # the single terminal outcome keeps no output and releases once.
        # The clipped client end (the request's own deadline) stops the
        # caller at that end with the content-free deadline refusal.
        wire_late = _wire_request("req-late", deadline=0.4)
        collaborator.worker_delay = 1.0
        late_result = []
        thread_late = _request_thread(client, wire_late, late_result)
        assert _wait(lambda: late_result)
        thread_late.join(5.0)
        assert late_result[0][0] == "error"
        assert type(late_result[0][1]) is RerankTransportRefusal
        assert late_result[0][1].reason == "deadline exceeded"
        assert _wait(
            lambda: (
                isinstance(collaborator.finish_outcomes[-1], Refused)
                and collaborator.finish_outcomes[-1].reason == "terminal"
            )
        )
        assert _wait(lambda: transport.inflight_count == 0)
        assert transport.results(OWNER) == {}
        collaborator.worker_delay = 0.0

        # (i) A readiness identity mismatch has a distinct non-ready
        # observation at the caller.
        with pytest.raises(RerankTransportRefusal) as exc:
            other.readiness()
        assert exc.value.reason == "identity mismatch"
        assert transport.close() is True
    finally:
        _close_all(clients, transport, root)


def test_single_deadline_across_phased_io(tmp_path):
    """Requirement 3: one single end across the phased round trip.

    One single wall-clock end spans the exchange on both ends: the
    client's remaining-budget input (clipped to the shorter per-call
    budget, the request's own deadline) ends its phased round trip at
    one end (no partial reply), and the server's one connection
    deadline spans its header/body/result/write phases so the result
    phase ends the round trip at that same single end.
    """
    # The client end: the caller's remaining budget is the single end
    # across send and receive; the worker never delivers in time.
    root1 = _root(tmp_path, "private-a")
    holder1 = {}
    collaborator1 = ControlledCollaborator(holder1)
    transport1 = _open(root1, collaborator1)
    holder1["transport"] = transport1
    collaborator1.block_workers = True
    collaborator1.worker_hold = 1.2
    client1 = _client(root1, deadline_seconds=0.5)
    clients = [client1]
    try:
        assert transport1.warm() is True
        wire1 = _wire_request("req-sd-1", deadline=0.8)
        started = time.monotonic()
        with pytest.raises(RerankTransportRefusal) as exc:
            client1.rerank(wire1)
        elapsed = time.monotonic() - started
        assert exc.value.reason == "deadline exceeded"
        assert elapsed < 1.5  # one end, not a per-phase sum
        # The terminal outcome stays single: no output was delivered, and
        # the in-flight reservation releases exactly once at quiescence.
        assert _wait(lambda: transport1.inflight_count == 0, timeout=6.0)
        assert transport1.results(OWNER) == {}
        assert transport1.close() is True
        assert transport1.owned_threads == 0
    finally:
        _close_all(clients, transport1, root1)

    # The server end: the one connection deadline spans the header/body/
    # result/write phases; the result phase ends the round trip at that
    # same single end with a bounded refusal, not a per-phase sum.
    root2 = _root(tmp_path, "private-b")
    holder2 = {}
    collaborator2 = ControlledCollaborator(holder2)
    transport2 = _open(root2, collaborator2, connection_deadline_seconds=0.8)
    holder2["transport"] = transport2
    collaborator2.block_workers = True
    collaborator2.worker_hold = 1.5
    client2 = _client(root2)
    clients2 = [client2]
    try:
        assert transport2.warm() is True
        wire2 = _wire_request("req-sd-2", deadline=5.0)
        second = []
        _request_thread(client2, wire2, second)
        started = time.monotonic()
        assert _wait(lambda: second, timeout=5.0)
        elapsed = time.monotonic() - started
        assert second[0][0] == "ok"
        assert type(second[0][1]) is RerankWireRefusal
        assert second[0][1].reason == "deadline exceeded"
        assert elapsed < 3.0  # ended at the one connection deadline
        assert _wait(lambda: transport2.inflight_count == 0, timeout=6.0)
        assert transport2.close() is True
        assert transport2.owned_threads == 0
    finally:
        _close_all(clients2, transport2, root2)

    # The client end, clipped to the request end: the caller's retained
    # budget is long, but the request's own deadline is the shorter
    # per-call budget, so the wait ends at the request end rather than
    # at the retained budget or the worker hold.
    root3 = _root(tmp_path, "private-c")
    holder3 = {}
    collaborator3 = ControlledCollaborator(holder3)
    transport3 = _open(root3, collaborator3)
    holder3["transport"] = transport3
    collaborator3.block_workers = True
    collaborator3.worker_hold = 1.5
    client3 = _client(root3, deadline_seconds=15.0)
    clients3 = [client3]
    try:
        assert transport3.warm() is True
        wire3 = _wire_request("req-sd-3", deadline=0.4)
        started = time.monotonic()
        with pytest.raises(RerankTransportRefusal) as exc:
            client3.rerank(wire3)
        elapsed = time.monotonic() - started
        assert exc.value.reason == "deadline exceeded"
        assert elapsed < 1.5  # clipped to the request end, not the hold
        assert _wait(lambda: transport3.inflight_count == 0, timeout=6.0)
        assert transport3.results(OWNER) == {}
        assert transport3.close() is True
        assert transport3.owned_threads == 0
    finally:
        _close_all(clients3, transport3, root3)


def test_readiness_observations_distinct(tmp_path):
    """Requirement 4: warm failure, closed worker, healthy transition."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    collaborator.warm_failures = 1
    transport = _open(root, collaborator)
    holder["transport"] = transport
    client = _client(root)
    clients = [client]
    try:
        # A warm failure degrades the observation truthfully: the process
        # is reachable, the model is not loaded.
        assert transport.warm() is False
        assert client.readiness().status == "running"
        assert transport.status == "running"
        assert transport.readiness() is False

        # The intended healthy transition proves the application-level
        # round trip from the same loaded state.
        assert transport.warm() is True
        assert client.readiness().status == "warmed"
        wire = _wire_request("req-rdy-1")
        executed = client.rerank(wire)
        assert type(executed) is RerankWireExecuted
        assert executed.request_id == "req-rdy-1"

        # The closed worker observation is distinct: the probe answers
        # from the same loaded state, and the socket is gone.
        assert transport.close() is True
        assert transport.owned_threads == 0
        assert transport.status == "closed"
        assert transport.readiness() is False
        assert not (root / RERANK_SOCKET_NAME).exists()
        with pytest.raises(RerankTransportRefusal) as exc:
            client.readiness()
        assert exc.value.reason == "connect refused"
    finally:
        _close_all(clients, transport, root)


def test_cancel_oracle(tmp_path):
    """Requirement 1/2: saturation refuses; scoped cancel; unknown operations
    never reach the owner."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = _open(root, collaborator, max_inflight=1)
    holder["transport"] = transport
    client = _client(root)
    second_client = _client(root)
    clients = [client, second_client]
    try:
        assert transport.warm() is True

        # One in-flight blocked operation holds the single in-flight slot.
        collaborator.block_workers = True
        wire1 = _wire_request("req-c1")
        first = []
        thread1 = _request_thread(client, wire1, first)
        assert _wait(lambda: transport.inflight_count == 1)
        assert _wait(lambda: len(collaborator.starts) == 1)
        work1 = collaborator.starts[0]
        assert work1.request.request_id == "req-c1"

        # The in-flight bound is saturated: a second request refuses at
        # admission with the fixed word, without any collaborator effect
        # and without a queue entry (the pending bound accounts the
        # admission phase, not a backlog).
        wire2 = _wire_request("req-c2")
        with pytest.raises(RerankTransportRefusal) as exc:
            second_client.rerank(wire2)
        assert exc.value.reason == "admission refused"
        assert [w.request.request_id for w in collaborator.starts] == ["req-c1"]
        assert transport.pending_count == 0
        assert transport.queue == ()
        assert transport.inflight_count == 1
        # The live operation handles are observable for the verified
        # owner, in-process and over the wire discovery route (the
        # client's round trip returns the same exact identities).
        live = dict(transport.live_operations())
        assert live == {work1.operation: "req-c1"}
        assert client.live_operations() == live

        # An unknown operation refuses and never reaches the owner.
        with pytest.raises(RerankTransportRefusal) as exc:
            client.cancel("never-admitted", "op-0000000099")
        assert exc.value.reason == "operation unknown"
        assert collaborator.cancelled == []
        assert transport.inflight_count == 1

        # A cancel for the exact live operation, by its exact per-admission
        # handle, settles the single terminal CANCELLED outcome with one
        # collaborator effect; the connection observes the terminal refusal.
        op1 = work1.operation
        client.cancel("req-c1", op1)
        assert _wait(lambda: transport.inflight_count == 0)
        assert len(collaborator.cancelled) == 1
        assert collaborator.cancelled[0].operation == op1
        assert collaborator.cancelled[0].wire.request_id == "req-c1"
        assert _wait(lambda: first)
        thread1.join(5.0)
        assert first[0][0] == "error"
        assert type(first[0][1]) is RerankTransportRefusal
        assert first[0][1].reason == "operation cancelled"
        assert transport.state(op1) == "cancelled"
        assert transport.results(OWNER) == {}

        # The freed slot admits a fresh request, which completes: the
        # cancellation and completion outcomes stayed distinct.
        collaborator.block_workers = False
        executed2 = client.rerank(wire2)
        assert type(executed2) is RerankWireExecuted
        assert executed2.request_id == "req-c2"
        assert transport.close() is True
    finally:
        _close_all(clients, transport, root)


def test_stale_cancel_exact_operation_binding(tmp_path):
    """A delayed cancel for a previous operation cannot cancel the
    re-admitted operation that reuses the request ID."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = _open(root, collaborator, max_inflight=1, max_terminal_records=4)
    holder["transport"] = transport
    client = _client(root)
    second = _client(root)
    clients = [client, second]
    try:
        assert transport.warm() is True

        # op-1: the request ID that will later be reused.
        a1 = client.rerank(_wire_request("req-reuse"))
        assert type(a1) is RerankWireExecuted
        op_a1 = collaborator.starts[0].operation
        assert collaborator.starts[0].wire.request_id == "req-reuse"

        # Fill the bounded terminal records so op-1's record is evicted.
        for index in range(4):
            filler = client.rerank(_wire_request(f"req-fill-{index}"))
            assert type(filler) is RerankWireExecuted

        # op-2: the same request ID is re-admitted as a new operation.
        collaborator.block_workers = True
        wire_a2 = _wire_request("req-reuse")
        blocked = []
        thread = _request_thread(second, wire_a2, blocked)
        assert _wait(lambda: transport.inflight_count == 1)
        assert _wait(lambda: len(collaborator.starts) == 6)
        op_a2 = collaborator.starts[-1].operation
        assert op_a2 != op_a1
        assert collaborator.starts[-1].wire.request_id == "req-reuse"

        # The stale delayed cancel for op-1 (same request ID) refuses...
        with pytest.raises(RerankTransportRefusal) as exc:
            client.cancel("req-reuse", op_a1)
        assert exc.value.reason in ("operation unknown", "operation terminal")
        # ...and cannot cancel the re-admitted operation that reuses it.
        assert collaborator.cancelled == []
        assert transport.inflight_count == 1
        assert type(transport.state(op_a2)) is str
        assert transport.state(op_a2) in ("pending", "starting", "running")

        # A mismatched operation/request ID pair also refuses content-safe.
        with pytest.raises(RerankTransportRefusal) as exc:
            client.cancel("req-other", op_a2)
        assert exc.value.reason == "operation mismatch"
        assert transport.inflight_count == 1

        # The live operation still completes: the binding was exact.
        collaborator.block_workers = False
        collaborator.worker_gate.set()
        assert _wait(lambda: blocked)
        thread.join(5.0)
        assert blocked[0][0] == "ok"
        assert type(blocked[0][1]) is RerankWireExecuted
        assert blocked[0][1].request_id == "req-reuse"
        assert collaborator.cancelled == []
        assert transport.close() is True
    finally:
        _close_all(clients, transport, root)


def test_socket_lifecycle_and_construction_bounds(tmp_path):
    """Socket lifetime ownership and trusted-input construction bounds."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)

    # A stale socket file refuses before bind.
    (root / RERANK_SOCKET_NAME).write_bytes(b"stale")
    with pytest.raises(RerankTransportError) as exc:
        RerankLocalTransport(
            root,
            UID,
            collaborator,
            model_fingerprint=MODEL_FP,
            tokenizer_fingerprint=TOKENIZER_FP,
            clock=time.monotonic,
        ).open()
    assert "stale socket" in str(exc.value)
    (root / RERANK_SOCKET_NAME).unlink()

    # Trusted inputs are content-free validated.
    with pytest.raises(RerankTransportError) as exc:
        RerankLocalTransport(
            root,
            True,
            collaborator,
            model_fingerprint=MODEL_FP,
            tokenizer_fingerprint=TOKENIZER_FP,
            clock=time.monotonic,
        )
    assert "authorized principal refused" in str(exc.value)
    with pytest.raises(RerankTransportError) as exc:
        RerankLocalTransport(
            root,
            UID,
            collaborator,
            model_fingerprint="sha256:zz",
            tokenizer_fingerprint=TOKENIZER_FP,
            clock=time.monotonic,
        )
    assert "identity block refused" in str(exc.value)

    # Direct header construction keeps strict sane owner-header syntax:
    # an unsupported control or non-ASCII declared owner is a typed
    # fixed-word refusal before I/O (the ordinary mismatched-owner
    # fixtures keep the server-side mismatch path).
    with pytest.raises(RerankTransportError) as exc:
        RerankLocalClient(
            root,
            expected_model_fingerprint=MODEL_FP,
            expected_tokenizer_fingerprint=TOKENIZER_FP,
            declared_owner="bad\r\nowner",
        )
    assert "owner declaration refused" in str(exc.value)
    with pytest.raises(RerankTransportError) as exc:
        RerankLocalClient(
            root,
            expected_model_fingerprint=MODEL_FP,
            expected_tokenizer_fingerprint=TOKENIZER_FP,
            declared_owner="bad\u00e9",
        )
    assert "owner declaration refused" in str(exc.value)

    # A non-0700 root is refused.
    open_root = tmp_path / "open-private"
    open_root.mkdir(mode=0o755)
    os.chmod(open_root, 0o755)
    with pytest.raises(RerankTransportError) as exc:
        RerankLocalTransport(
            open_root,
            UID,
            collaborator,
            model_fingerprint=MODEL_FP,
            tokenizer_fingerprint=TOKENIZER_FP,
            clock=time.monotonic,
        )
    assert "private root refused" in str(exc.value)

    # One transport is one listener; a double open refuses.
    transport = _open(root, collaborator)
    holder["transport"] = transport
    with pytest.raises(RerankTransportError) as exc:
        transport.open()
    assert "listener busy" in str(exc.value)
    assert (root / RERANK_SOCKET_NAME).exists()

    # Idle close on one healthy listener actually releases the owned
    # threads: the accept loop and every accepted handler are joined
    # before close returns, and the socket file is gone.
    assert transport.warm() is True
    idle_client = _client(root)
    try:
        assert idle_client.readiness().status == "warmed"
        assert transport.owned_threads >= 1
    finally:
        idle_client.close()
    assert transport.close() is True
    assert transport.close() is True
    assert not (root / RERANK_SOCKET_NAME).exists()
    assert transport.owned_threads == 0

    # A close busy refusal keeps the running listener and leaves the
    # terminal cleanup retryable: the socket stays, a following request
    # still executes on the same socket, and only the release after the
    # in-flight work settles returns True.
    root_busy = _root(tmp_path, "private-busy")
    holder_busy = {}
    collaborator_busy = ControlledCollaborator(holder_busy)
    transport_busy = _open(root_busy, collaborator_busy)
    holder_busy["transport"] = transport_busy
    assert transport_busy.warm() is True
    busy_client = _client(root_busy)
    busy_second = _client(root_busy)
    clients_busy = [busy_client, busy_second]
    try:
        collaborator_busy.block_workers = True
        busy_result = []
        busy_thread = _request_thread(busy_second, _wire_request("req-busy-1"), busy_result)
        assert _wait(lambda: transport_busy.inflight_count == 1)
        # While the owner holds work, close refuses without stopping the
        # running listener.
        assert transport_busy.close() is False
        assert transport_busy.status == "warmed"
        assert (root_busy / RERANK_SOCKET_NAME).exists()
        assert transport_busy.owned_threads >= 1
        # The listener remains active: unblock the in-flight work, then
        # a following request is admitted and executes on the same
        # socket.
        collaborator_busy.block_workers = False
        collaborator_busy.worker_gate.set()
        assert _wait(lambda: busy_result)
        busy_thread.join(5.0)
        assert busy_result[0][0] == "ok"
        assert type(busy_result[0][1]) is RerankWireExecuted
        assert _wait(lambda: transport_busy.inflight_count == 0)
        following = busy_client.rerank(_wire_request("req-busy-2"))
        assert type(following) is RerankWireExecuted
        assert following.request_id == "req-busy-2"
        # The terminal cleanup completes retryably: release true, the
        # owned threads actually stopped, the socket gone.
        assert transport_busy.close() is True
        assert transport_busy.close() is True
        assert transport_busy.owned_threads == 0
        assert not (root_busy / RERANK_SOCKET_NAME).exists()
    finally:
        _close_all(clients_busy, transport_busy, root_busy)


def test_abnormal_termination_wired_to_owner(tmp_path):
    """A controlled worker crash settles FAILED through the boundary."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    collaborator.worker_crash = True
    transport = _open(root, collaborator)
    holder["transport"] = transport
    client = _client(root)
    clients = [client]
    try:
        assert transport.warm() is True
        wire = _wire_request("req-abnormal-1")
        result = []
        thread = _request_thread(client, wire, result)
        assert _wait(lambda: len(collaborator.starts) == 1)
        op = collaborator.starts[0].operation
        # The abnormal termination settles the single terminal FAILED
        # outcome through the transport boundary; the in-flight
        # reservation releases exactly once.
        assert _wait(lambda: transport.state(op) == "failed")
        assert _wait(lambda: transport.inflight_count == 0)
        assert _wait(lambda: result)
        thread.join(5.0)
        assert result[0][0] == "ok"
        refusal = result[0][1]
        assert type(refusal) is RerankWireRefusal
        assert refusal.request_id == "req-abnormal-1"
        assert refusal.reason == "reranker unavailable"
        # The abnormal outcome was recorded at the boundary and the
        # owner kept no output.
        assert any(
            isinstance(outcome, Outcome) and outcome.state == "failed"
            for outcome in collaborator.finish_outcomes
        )
        assert transport.results(OWNER) == {}
        assert transport.close() is True
        assert transport.owned_threads == 0
    finally:
        _close_all(clients, transport, root)


def test_never_opened_second_instance_close_is_inert(tmp_path):
    """A second transport on the same root, never opened, cannot remove
    the first instance's socket on close (tracked-identity unlink)."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = _open(root, collaborator)
    holder["transport"] = transport
    identity = transport._socket_identity
    client = _client(root)
    clients = [client]
    try:
        assert transport.warm() is True
        executed = client.rerank(_wire_request("req-nio-1"))
        assert type(executed) is RerankWireExecuted
        # The second transport is constructed against the same root but
        # is never opened: it publishes no listener and tracks no socket
        # identity.
        second = RerankLocalTransport(
            root,
            UID,
            ControlledCollaborator({}),
            model_fingerprint=MODEL_FP,
            tokenizer_fingerprint=TOKENIZER_FP,
            clock=time.monotonic,
        )
        assert second._socket_identity is None
        assert second.close() is True
        # The first instance's socket file and tracked identity are
        # untouched, and the first instance still serves.
        assert (root / RERANK_SOCKET_NAME).exists()
        assert transport._socket_identity == identity
        assert client.readiness().status == "warmed"
        again = client.rerank(_wire_request("req-nio-2"))
        assert type(again) is RerankWireExecuted
        assert transport.close() is True
        assert not (root / RERANK_SOCKET_NAME).exists()
    finally:
        _close_all(clients, transport, root)


def test_open_rollback_when_close_wins_the_publication_window(tmp_path):
    """A close that completes inside the post-bind setup window is not
    published; the owned partial listener is rolled back by its tracked
    identity, and a retry can reuse the exact path."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    closed = threading.Event()
    close_result = {}

    def open_fault(phase: str) -> None:
        assert phase == "bound"

        def closer() -> None:
            close_result["return"] = transport.close()
            closed.set()

        threading.Thread(target=closer, daemon=True).start()
        assert closed.wait(5.0)

    transport = RerankLocalTransport(
        root,
        UID,
        ControlledCollaborator({}),
        model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=TOKENIZER_FP,
        clock=time.monotonic,
        open_fault=open_fault,
    )
    retry = None
    clients = []
    try:
        with pytest.raises(RerankTransportError) as exc:
            transport.open()
        assert "listener busy" in str(exc.value)
        # The owned partial listener was rolled back by its tracked
        # device/inode: no socket file, nothing published, no owned
        # threads.  The post-bind close control could not yet release the
        # in-progress setup, so it reported not-released; a retry
        # publishes True only after the owned path cleanup and thread
        # termination are actually complete.
        assert not (root / RERANK_SOCKET_NAME).exists()
        assert transport._listener is None
        assert transport._accept_thread is None
        assert transport.owned_threads == 0
        assert close_result["return"] is False
        assert transport.close() is True
        assert transport.close() is True
        # A fresh instance can reuse the exact path and serves.
        retry = _open(root, collaborator)
        holder["transport"] = retry
        client = _client(root)
        clients.append(client)
        assert retry.warm() is True
        executed = client.rerank(_wire_request("req-rb-1"))
        assert type(executed) is RerankWireExecuted
        assert retry.close() is True
    finally:
        if retry is not None:
            _close_all(clients, retry, root)


def test_close_release_verified_against_path_state(tmp_path, monkeypatch):
    """close publishes True only against confirmed path state: an ordinary
    non-absence metadata failure on the recorded owned socket leaves close
    False and retryable (nothing removed unverified), and a verified
    different inode releases without removing the foreign file."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = _open(root, collaborator)
    holder["transport"] = transport
    client = _client(root)
    clients = [client]
    socket_path = root / RERANK_SOCKET_NAME
    try:
        assert transport.warm() is True
        executed = client.rerank(_wire_request("req-rl-1"))
        assert type(executed) is RerankWireExecuted
        # An ordinary non-absence metadata failure (EIO) on the recorded
        # owned socket: close cannot confirm the release, reports
        # not-released, and removes nothing unverified.  Bind the fault to
        # the exact Path.lstat method both production cleanup
        # observations call (the interpreter method, not an os lookup),
        # for the exact owned socket only, and verify it was observed.
        path_cls = type(socket_path)
        real_lstat = path_cls.lstat
        lstat_state = {"faults": 0}

        def failing_lstat(self, *args, **kwargs):
            if os.fspath(self) == str(socket_path):
                lstat_state["faults"] += 1
                raise OSError(5, "Input/output error")
            return real_lstat(self, *args, **kwargs)

        monkeypatch.setattr(path_cls, "lstat", failing_lstat)
        try:
            assert transport.close() is False
            # Both production cleanup observations (the unlink identity
            # check and the released check) observed the fault.
            assert lstat_state["faults"] >= 2
            assert socket_path.exists()
            assert transport.owned_threads == 0
        finally:
            # Restore normal test state even if an assertion failed.
            monkeypatch.setattr(path_cls, "lstat", real_lstat)
        # Retry after the metadata state recovers: the exact recorded
        # identity is removed and the confirmed absence publishes True.
        assert transport.close() is True
        assert not socket_path.exists()
        # A verified different inode at the path is not this transport's
        # file: close releases without removing it.
        retry = _open(root, collaborator)
        holder["transport"] = retry
        foreign = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            # Replace the path entry under the live listener: the bound
            # fd is unaffected, the path now carries a different inode.
            socket_path.unlink()
            foreign.bind(str(socket_path))
            assert retry.close() is True
            assert socket_path.exists()  # the foreign inode was not removed
        finally:
            foreign.close()
            if socket_path.exists():
                socket_path.unlink()
    finally:
        _close_all(clients, transport, root)


def test_open_setup_failure_fault_and_retry_cleanup(tmp_path, monkeypatch):
    """One focused fault-and-retry fixture over the bounded setup state:
    the captured bind inode is the cleanup ownership retained through a
    failed post-bind setup (close retries the exact inode instead of
    reporting released), a later bind's capture clears a prior
    unresolved bound path, and a failed identity observation keeps the
    bound path unresolved (close False while it exists or cannot be
    observed, True after confirmed absence, no UID-only unlink)."""
    root = _root(tmp_path)
    socket_path = root / RERANK_SOCKET_NAME
    real_lstat = os.lstat
    real_listen = socket.socket.listen
    real_unlink = os.unlink

    def make_flaky_lstat():
        state = {"done": False}

        def flaky_lstat(p, *args, **kwargs):
            if not state["done"]:
                try:
                    st = real_lstat(p)
                except OSError:
                    st = None
                if (
                    st is not None
                    and os.fspath(p) == str(socket_path)
                    and stat.S_ISSOCK(st.st_mode)
                ):
                    # The first observation of a socket at the path can
                    # only be the file the bind just created: fail the
                    # identity observation once.
                    state["done"] = True
                    raise OSError(5, "Input/output error")
            return real_lstat(p, *args, **kwargs)

        return flaky_lstat

    # --- First object: the captured bind inode is retained as retryable
    # cleanup ownership, and its later bind clears the unresolved path.
    monkeypatch.setattr(os, "lstat", make_flaky_lstat())
    first = RerankLocalTransport(
        root,
        UID,
        ControlledCollaborator({}),
        model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=TOKENIZER_FP,
        clock=time.monotonic,
    )
    with pytest.raises(RerankTransportError) as exc:
        first.open()
    assert "stale socket" in str(exc.value)
    # No UID-only unlink of a socket with no recorded identity: the
    # bound path is left in place, unresolved on this object.
    assert socket_path.exists()
    assert first._socket_identity is None
    assert first._unresolved_bound_path is True
    socket_path.unlink()
    # A second open on the same object: the bind captures its exact
    # inode (clearing the unresolved path), the listen step then
    # faults, and the rollback unlink is faulted, so the captured
    # inode stays on disk as the object's cleanup ownership.
    listen_state = {"done": False}

    def flaky_listen(self, backlog):
        if not listen_state["done"]:
            listen_state["done"] = True
            raise OSError(5, "Input/output error")
        return real_listen(self, backlog)

    unlink_state = {"fault": True}

    def faulted_unlink(p, *args, **kwargs):
        if unlink_state["fault"] and os.fspath(p) == str(socket_path):
            raise OSError(5, "Input/output error")
        return real_unlink(p, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "listen", flaky_listen)
    monkeypatch.setattr(os, "unlink", faulted_unlink)
    with pytest.raises(RerankTransportError) as exc:
        first.open()
    assert "stale socket" in str(exc.value)
    # The first known rollback could not remove the exact inode, and
    # the captured identity is the retained cleanup ownership that
    # cleared the unresolved path.
    st = real_lstat(str(socket_path))
    assert first._socket_identity == (st.st_dev, st.st_ino)
    assert first._unresolved_bound_path is False
    assert socket_path.exists()
    # While the unlink still faults, close retries the exact owned
    # inode rather than reporting released.
    assert first.close() is False
    assert socket_path.exists()
    # The retry removes the captured inode and the confirmed absence
    # publishes True; a repeated close stays released.
    unlink_state["fault"] = False
    assert first.close() is True
    assert first.close() is True
    assert not socket_path.exists()

    # --- Second object on the same root: a failed identity observation
    # retains the unresolved bound path.
    monkeypatch.setattr(os, "lstat", make_flaky_lstat())
    second = RerankLocalTransport(
        root,
        UID,
        ControlledCollaborator({}),
        model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=TOKENIZER_FP,
        clock=time.monotonic,
    )
    with pytest.raises(RerankTransportError) as exc:
        second.open()
    assert "stale socket" in str(exc.value)
    assert socket_path.exists()
    assert second._socket_identity is None
    assert second._unresolved_bound_path is True
    # The unresolved bound path is not released while it still exists:
    # close cannot remove a socket with no recorded identity.
    assert second.close() is False
    assert socket_path.exists()
    # Nor while the path cannot be observed: no failure mode is proof
    # of absence.
    def broken_lstat(p, *args, **kwargs):
        if os.fspath(p) == str(socket_path):
            raise OSError(5, "Input/output error")
        return real_lstat(p, *args, **kwargs)

    monkeypatch.setattr(os, "lstat", broken_lstat)
    assert second.close() is False
    monkeypatch.setattr(os, "lstat", real_lstat)
    # Recovered and still present: still not released.
    assert second.close() is False
    assert socket_path.exists()
    # The confirmed absence publishes True on the same object, and a
    # repeated close stays released.
    socket_path.unlink()
    assert second.close() is True
    assert second.close() is True
    assert not socket_path.exists()


def test_single_absolute_end_across_phased_io_causal(tmp_path):
    """One absolute end across connect, write and the phased receive:
    a result arriving after the client end is refused, the late delivery
    is refused at the owner, and a subsequent normal call still executes
    on the same client (no per-phase relative floor)."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = _open(root, collaborator)
    holder["transport"] = transport
    client = _client(root, deadline_seconds=0.3)
    clients = [client]
    try:
        assert transport.warm() is True
        # The worker is not blocked: the operation reaches RUNNING and
        # only then delivers, after the client's absolute end (0.3s) and
        # the ownership deadline (the request's 0.5s).
        collaborator.worker_delay = 0.8
        wire = _wire_request("req-abs-1", deadline=0.5)
        started = time.monotonic()
        with pytest.raises(RerankTransportRefusal) as exc:
            client.rerank(wire)
        elapsed = time.monotonic() - started
        assert exc.value.reason == "deadline exceeded"
        assert elapsed < 1.5  # ended at the one absolute end
        # The late delivery is refused at the owner after expiry; the
        # single terminal outcome keeps no output and releases once.
        assert _wait(
            lambda: (
                len(collaborator.finish_outcomes) > 0
                and isinstance(collaborator.finish_outcomes[-1], Refused)
                and collaborator.finish_outcomes[-1].reason == "terminal"
            ),
            timeout=8.0,
        )
        assert transport.results(OWNER) == {}
        assert _wait(lambda: transport.inflight_count == 0, timeout=6.0)
        # A subsequent normal call on the same client still executes:
        # each exchange is bounded by its own end, nothing is poisoned.
        collaborator.worker_delay = 0.0
        executed = client.rerank(_wire_request("req-abs-2", deadline=0.25))
        assert type(executed) is RerankWireExecuted
        assert executed.request_id == "req-abs-2"
        assert transport.close() is True
    finally:
        _close_all(clients, transport, root)


def test_operation_end_only_narrows_the_single_end(tmp_path):
    """The trusted internal absolute end narrows the single end before
    request encoding; a past end and an untrusted end refuse before I/O
    without any further collaborator effect, and the late delivery is
    refused at the owner after expiry (the slot releases once)."""
    root = _root(tmp_path)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = _open(root, collaborator)
    holder["transport"] = transport
    client = _client(root)  # long retained budget
    clients = [client]
    try:
        assert transport.warm() is True
        # Without the clip the call would wait the request's 2s deadline
        # (a wire refusal at ~2s); the trusted absolute end narrows it to
        # 0.3s and the phased exchange ends there.  The worker is not
        # blocked: it delivers at 2.8s, after the operation's 2s
        # ownership deadline, so the late delivery settles the outcome
        # and releases the slot.
        collaborator.worker_delay = 2.8
        wire = _wire_request("req-oe-1", deadline=2.0)
        started = time.monotonic()
        with pytest.raises(RerankTransportRefusal) as exc:
            client.rerank(wire, operation_end=time.monotonic() + 0.3)
        elapsed = time.monotonic() - started
        assert exc.value.reason == "deadline exceeded"
        assert elapsed < 1.0  # narrowed to the clip, not the request end
        assert len(collaborator.starts) == 1
        # An already-past end refuses before any I/O; an untrusted end
        # (non-numeric or bool) is a typed refusal.  Neither is admitted
        # and neither reaches the collaborator or the wire.
        with pytest.raises(RerankTransportRefusal) as exc:
            client.rerank(_wire_request("req-oe-2"), operation_end=time.monotonic() - 1.0)
        assert exc.value.reason == "deadline exceeded"
        for bad in ("x", True):
            with pytest.raises(RerankTransportError) as exc:
                client.rerank(_wire_request("req-oe-3"), operation_end=bad)
            assert "operation end refused" in str(exc.value)
        assert len(collaborator.starts) == 1
        # The late delivery is refused at the owner after expiry; the
        # single terminal outcome keeps no output, the slot releases
        # exactly once, and the transport releases.
        assert _wait(
            lambda: (
                len(collaborator.finish_outcomes) > 0
                and isinstance(collaborator.finish_outcomes[-1], Refused)
                and collaborator.finish_outcomes[-1].reason == "terminal"
            ),
            timeout=8.0,
        )
        assert _wait(lambda: transport.inflight_count == 0, timeout=8.0)
        assert transport.results(OWNER) == {}
        assert transport.close() is True
    finally:
        _close_all(clients, transport, root)
