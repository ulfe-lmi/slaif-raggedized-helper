"""Integration witness for the private fixed-end readiness entry
(PAR-014-SERVING-RERANK-READINESS-END-A).

The envelope mirrors the owned local transport suite: a 0700 tmp_path
private root, one real AF_UNIX socket bound by the transport under test,
callers through the owned private socket exchange (one socket per
exchange, each blocking phase clipped to the remaining budget of the
single end), the pinned synthetic definition fingerprints configured on
both ends, and test-owned daemon workers only.  No model, warmup
workload, pair exchange, query work, GPU, network, download or installed
resource is involved; the fixed-end observation is traced over the same
readiness route the retained relative entry uses.  Bounded pytest in
owned scratch: wall 120s, CPU 60s, address space 1 GiB.  RERANK-01
NOT_RUN; DHA NONE.

Witnesses:
1. the positive owned synthetic local fixture traces the same readiness
   route and nominal result under the earlier of the trusted operation
   end and the retained client deadline, with no model, warmup, pair or
   query work in the observation, the running versus warmed labels
   distinguished, and the retained relative entry keeping its caller
   contract;
2. the bounded controls exercise a foreign or spent end before the
   exchange, a late reply, a malformed reply, a model or tokenizer
   identity mismatch, a time crossing during result construction, and
   preservation of the exact fixed refusal words (interruption
   identity), with the existing content-free refusals stable.
"""

from __future__ import annotations

import dataclasses
import json
import os
import socket
import threading
import time
from pathlib import Path

import pytest

import test_rerank_local_transport as transport_test

from slaif_raggedized_helper.rerank_local_transport import (
    RERANK_SOCKET_NAME,
    RerankLocalClient,
    RerankReadiness,
    RerankTransportError,
    RerankTransportRefusal,
)

MODEL_FP = transport_test.MODEL_FP
TOKENIZER_FP = transport_test.TOKENIZER_FP
OTHER_FP = transport_test.OTHER_FP
UID = transport_test.UID
OWNER = transport_test.OWNER


class _SteppedMonotonic:
    """A bounded synthetic wall clock for deadline witnesses.

    Calls from one designated thread advance the clock by a fixed step;
    calls from every other thread observe the current value without
    advancing it, so the owned server threads (accept loop, handlers)
    keep a stable view while the caller's single end is driven across
    the exchange deterministically.
    """

    def __init__(self, start: float, step: float, advancing_thread: int) -> None:
        self._value = float(start)
        self._step = float(step)
        self._advancing_thread = advancing_thread

    def __call__(self) -> float:
        if threading.get_ident() == self._advancing_thread:
            value = self._value
            self._value += self._step
            return value
        return self._value


class _ScriptedPeer:
    """One owned AF_UNIX peer answering scripted replies on the private
    socket path (fixture only; no transport and no peer verification).

    Each accepted exchange is answered from the head of the reply table
    with a fixed status line, a Content-Length header and the payload
    bytes, then the connection is closed.  The listener closes when the
    table is exhausted.
    """

    def __init__(self, root: Path, replies: list) -> None:
        self._path = root / RERANK_SOCKET_NAME
        self._replies = list(replies)
        self._listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._listener.bind(str(self._path))
        os.chmod(self._path, 0o600)
        self._listener.listen(8)
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self) -> None:
        while True:
            try:
                conn, _ = self._listener.accept()
            except OSError:
                return
            with conn:
                try:
                    conn.settimeout(5.0)
                    head = b""
                    while b"\r\n\r\n" not in head:
                        chunk = conn.recv(4096)
                        if not chunk:
                            return
                        head += chunk
                    length = 0
                    for line in head.split(b"\r\n"):
                        if line.lower().startswith(b"content-length:"):
                            length = int(line.partition(b":")[2].strip())
                    body = b""
                    while len(body) < length:
                        chunk = conn.recv(4096)
                        if not chunk:
                            break
                        body += chunk
                    status, payload = self._replies.pop(0)
                    head_out = (
                        f"HTTP/1.1 {status} Fixed\r\n"
                        f"Content-Length: {len(payload)}\r\n"
                        f"Connection: close\r\n\r\n"
                    ).encode("ascii")
                    conn.sendall(head_out + payload)
                except (OSError, ValueError, IndexError):
                    pass
            if not self._replies:
                try:
                    self._listener.close()
                except OSError:
                    pass
                return

    def close(self) -> None:
        try:
            self._listener.close()
        except OSError:
            pass
        self._thread.join(timeout=5.0)
        try:
            self._path.unlink()
        except OSError:
            pass


def test_fixed_end_readiness_nominal_under_earlier_end(tmp_path):
    """The positive owned synthetic local fixture traces the same
    readiness route and nominal result under the earlier of the trusted
    operation end and the retained client deadline."""
    root = transport_test._root(tmp_path)
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    transport = transport_test._open(root, collaborator)
    holder["transport"] = transport
    client = transport_test._client(root)  # retained 15.0s budget
    clients = [client]
    try:
        # Before warm: the observation under the earlier end (the 1.0s
        # trusted operation end, earlier than the retained 15.0s client
        # budget) carries the running label and the pinned definition
        # fingerprints, and nothing else.
        started = time.monotonic()
        value = client._readiness_fixed_end(time.monotonic() + 1.0)
        elapsed = time.monotonic() - started
        assert type(value) is RerankReadiness
        assert (
            value.status,
            value.model_fingerprint,
            value.tokenizer_fingerprint,
        ) == ("running", MODEL_FP, TOKENIZER_FP)
        assert [f.name for f in dataclasses.fields(value)] == [
            "status",
            "model_fingerprint",
            "tokenizer_fingerprint",
        ]
        assert elapsed < 1.0

        # No model, warmup, pair exchange or query work in the
        # readiness observation.
        assert collaborator.starts == []
        assert collaborator.warm_calls == 0
        assert collaborator.cancelled == []
        assert collaborator.stop_calls == 0
        assert transport.pending_count == 0
        assert transport.inflight_count == 0
        assert transport.results(OWNER) == {}

        # The retained relative entry keeps its caller contract on the
        # same loaded state.
        relative = client.readiness()
        assert (
            relative.status,
            relative.model_fingerprint,
            relative.tokenizer_fingerprint,
        ) == ("running", MODEL_FP, TOKENIZER_FP)

        # The warmed label is distinguished from running on the same
        # route and the same pinned fingerprints.
        assert transport.warm() is True
        warmed = client._readiness_fixed_end(time.monotonic() + 1.0)
        assert warmed.status == "warmed"
        assert (
            warmed.model_fingerprint,
            warmed.tokenizer_fingerprint,
        ) == (MODEL_FP, TOKENIZER_FP)

        # The retained client cap can be the earlier end: a 0.5s client
        # budget under a much later operation end still completes the
        # nominal observation under the cap.
        capped = transport_test._client(root, deadline_seconds=0.5)
        clients.append(capped)
        started = time.monotonic()
        value = capped._readiness_fixed_end(time.monotonic() + 10.0)
        elapsed = time.monotonic() - started
        assert value.status == "warmed"
        assert (
            value.model_fingerprint,
            value.tokenizer_fingerprint,
        ) == (MODEL_FP, TOKENIZER_FP)
        assert elapsed < 0.5
    finally:
        transport_test._close_all(clients, transport, root)


def test_fixed_end_foreign_or_spent_end_refuses_before_exchange(tmp_path):
    """A foreign or spent end refuses before the exchange, with no
    collaborator effect and no wire traffic; the content-free typed
    refusals stay stable."""
    root = transport_test._root(tmp_path)
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    transport = transport_test._open(root, collaborator)
    holder["transport"] = transport
    client = transport_test._client(root)
    clients = [client]
    try:
        # An already-past (spent) end refuses before any I/O.
        with pytest.raises(RerankTransportRefusal) as exc:
            client._readiness_fixed_end(time.monotonic() - 1.0)
        assert type(exc.value) is RerankTransportRefusal
        assert exc.value.reason == "deadline exceeded"

        # A foreign end (untrusted type or value, including a missing
        # end and an integer beyond the finite float range) is a typed
        # content-free refusal before any I/O.
        for bad in (None, True, "soon", float("inf"), float("nan"), 10 ** 400):
            with pytest.raises(RerankTransportError) as exc:
                client._readiness_fixed_end(bad)
            assert type(exc.value) is RerankTransportError
            assert "operation end refused" in str(exc.value)

        # Nothing reached the collaborator or the wire.
        assert collaborator.starts == []
        assert collaborator.warm_calls == 0
        assert transport.connections == 0
        assert transport.pending_count == 0
        assert (root / RERANK_SOCKET_NAME).exists()

        # The retained relative entry is unaffected.
        assert client.readiness().status == "running"
    finally:
        transport_test._close_all(clients, transport, root)


def test_fixed_end_identity_mismatch_refuses(tmp_path):
    """A model or tokenizer identity mismatch refuses on the fixed-end
    entry; the pinned fingerprints observe the nominal result; the
    retained relative entry and the construction refusals stay stable."""
    root = transport_test._root(tmp_path)
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    transport = transport_test._open(root, collaborator)
    holder["transport"] = transport
    model_mismatch = RerankLocalClient(
        root,
        expected_model_fingerprint=OTHER_FP,
        expected_tokenizer_fingerprint=TOKENIZER_FP,
        deadline_seconds=15.0,
    )
    tokenizer_mismatch = RerankLocalClient(
        root,
        expected_model_fingerprint=MODEL_FP,
        expected_tokenizer_fingerprint=OTHER_FP,
        deadline_seconds=15.0,
    )
    pinned = transport_test._client(root)
    clients = [model_mismatch, tokenizer_mismatch, pinned]
    try:
        assert transport.warm() is True
        for mismatch in (model_mismatch, tokenizer_mismatch):
            with pytest.raises(RerankTransportRefusal) as exc:
                mismatch._readiness_fixed_end(time.monotonic() + 1.0)
            assert type(exc.value) is RerankTransportRefusal
            assert exc.value.reason == "identity mismatch"

        # The pinned configured expected fingerprints observe the
        # nominal warmed result.
        value = pinned._readiness_fixed_end(time.monotonic() + 1.0)
        assert (
            value.status,
            value.model_fingerprint,
            value.tokenizer_fingerprint,
        ) == ("warmed", MODEL_FP, TOKENIZER_FP)

        # The retained relative entry is stable against the same
        # mismatch.
        with pytest.raises(RerankTransportRefusal) as exc:
            model_mismatch.readiness()
        assert exc.value.reason == "identity mismatch"

        # The content-free construction refusal remains stable.
        with pytest.raises(RerankTransportError) as exc:
            RerankLocalClient(
                root,
                expected_model_fingerprint="not-a-fingerprint",
                expected_tokenizer_fingerprint=TOKENIZER_FP,
            )
        assert "identity block refused" in str(exc.value)
    finally:
        transport_test._close_all(clients, transport, root)


def test_fixed_end_late_reply_refuses(tmp_path, monkeypatch):
    """A late reply: the single end is crossed before the reply can
    arrive, under the trusted operation end and under the retained
    client cap alone, with the fixed word preserved."""
    root = transport_test._root(tmp_path)
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    transport = transport_test._open(root, collaborator)
    holder["transport"] = transport
    client = transport_test._client(root)  # retained 15.0s budget
    capped = transport_test._client(root, deadline_seconds=0.5)
    clients = [client, capped]
    try:
        main = threading.get_ident()
        t0 = time.monotonic()
        fake = _SteppedMonotonic(t0, 0.9, main)
        monkeypatch.setattr(time, "monotonic", fake)
        # The trusted operation end (1.6s) is earlier than the retained
        # budget, but the single end is crossed before the connect
        # phase, so the reply can never arrive in time.
        with pytest.raises(RerankTransportRefusal) as exc:
            client._readiness_fixed_end(t0 + 1.6)
        assert type(exc.value) is RerankTransportRefusal
        assert exc.value.reason == "deadline exceeded"
        # The retained client cap alone (0.5s) ends the exchange earlier
        # than the much later operation end.
        with pytest.raises(RerankTransportRefusal) as exc:
            capped._readiness_fixed_end(t0 + 10.0)
        assert type(exc.value) is RerankTransportRefusal
        assert exc.value.reason == "deadline exceeded"
        # The refusals stayed before the exchange.
        assert collaborator.starts == []
        assert transport.connections == 0
        assert transport.pending_count == 0
        assert transport.inflight_count == 0

        # The transport is not poisoned once the real clock returns.
        monkeypatch.undo()
        value = client._readiness_fixed_end(time.monotonic() + 1.0)
        assert value.status == "running"
        assert client.readiness().status == "running"
    finally:
        transport_test._close_all(clients, transport, root)


def test_fixed_end_time_crossing_during_construction(tmp_path, monkeypatch):
    """A time crossing during result construction: the reply is received
    and decodable inside the single end, and the end is crossed before
    the release, so the complete observation is not released past the
    end."""
    root = transport_test._root(tmp_path)
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    transport = transport_test._open(root, collaborator)
    holder["transport"] = transport
    client = transport_test._client(root)
    clients = [client]
    try:
        main = threading.get_ident()
        t0 = time.monotonic()
        fake = _SteppedMonotonic(t0, 0.3, main)
        monkeypatch.setattr(time, "monotonic", fake)
        # The reply is fully received and decodable before the crossing;
        # the crossing then lands on the bounded release, where the
        # fixed word is preserved and the observation is not released.
        with pytest.raises(RerankTransportRefusal) as exc:
            client._readiness_fixed_end(t0 + 1.6)
        assert type(exc.value) is RerankTransportRefusal
        assert exc.value.reason == "deadline exceeded"

        # The transport is not poisoned once the real clock returns.
        monkeypatch.undo()
        value = client._readiness_fixed_end(time.monotonic() + 1.0)
        assert (
            value.status,
            value.model_fingerprint,
            value.tokenizer_fingerprint,
        ) == ("running", MODEL_FP, TOKENIZER_FP)
        assert client.readiness().status == "running"
    finally:
        transport_test._close_all(clients, transport, root)


def test_fixed_end_malformed_reply_refuses(tmp_path):
    """A malformed readiness reply refuses through the one existing
    bounded decode with the fixed words (the real route stays nominal
    first)."""
    root = transport_test._root(tmp_path)
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    transport = transport_test._open(root, collaborator)
    holder["transport"] = transport
    client = transport_test._client(root)
    clients = [client]
    try:
        value = client._readiness_fixed_end(time.monotonic() + 1.0)
        assert (
            value.status,
            value.model_fingerprint,
            value.tokenizer_fingerprint,
        ) == ("running", MODEL_FP, TOKENIZER_FP)
    finally:
        transport_test._close_all(clients, transport, root)

    peer_root = transport_test._root(tmp_path, "peer")
    malformed = [
        (200, b'{"status":"running","model_fingerprint":"trunc'),
        (
            200,
            json.dumps(
                {
                    "status": "running",
                    "model_fingerprint": MODEL_FP,
                    "tokenizer_fingerprint": TOKENIZER_FP,
                    "probe": "extra",
                },
                separators=(",", ":"),
                ensure_ascii=True,
            ).encode("ascii"),
        ),
        (200, b"x" * 1025),
    ]
    peer = _ScriptedPeer(peer_root, malformed)
    try:
        peer_client = transport_test._client(peer_root)
        words = ("reply interrupted", "reply interrupted", "reply bound exceeded")
        for word in words:
            with pytest.raises(RerankTransportRefusal) as exc:
                peer_client._readiness_fixed_end(time.monotonic() + 1.0)
            assert type(exc.value) is RerankTransportRefusal
            assert exc.value.reason == word
    finally:
        peer.close()


def test_fixed_end_preserves_interruption_identity(tmp_path, monkeypatch):
    """The exact fixed refusal word travels unchanged on every bounded
    refusal of the fixed-end entry, and the nominal release carries only
    the wire status and the two pinned definition fingerprints."""
    root = transport_test._root(tmp_path)
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    transport = transport_test._open(root, collaborator)
    holder["transport"] = transport
    client = transport_test._client(root)
    mismatch = RerankLocalClient(
        root,
        expected_model_fingerprint=OTHER_FP,
        expected_tokenizer_fingerprint=TOKENIZER_FP,
        deadline_seconds=15.0,
    )
    clients = [client, mismatch]
    observed = []
    try:
        with pytest.raises(RerankTransportRefusal) as exc:
            client._readiness_fixed_end(time.monotonic() - 1.0)
        observed.append((type(exc.value), exc.value.reason))
        with pytest.raises(RerankTransportRefusal) as exc:
            mismatch._readiness_fixed_end(time.monotonic() + 1.0)
        observed.append((type(exc.value), exc.value.reason))
        main = threading.get_ident()
        t0 = time.monotonic()
        monkeypatch.setattr(time, "monotonic", _SteppedMonotonic(t0, 0.9, main))
        with pytest.raises(RerankTransportRefusal) as exc:
            client._readiness_fixed_end(t0 + 1.6)
        observed.append((type(exc.value), exc.value.reason))
        monkeypatch.undo()
        assert observed == [
            (RerankTransportRefusal, "deadline exceeded"),
            (RerankTransportRefusal, "identity mismatch"),
            (RerankTransportRefusal, "deadline exceeded"),
        ]
        value = client._readiness_fixed_end(time.monotonic() + 1.0)
        assert dataclasses.asdict(value) == {
            "status": "running",
            "model_fingerprint": MODEL_FP,
            "tokenizer_fingerprint": TOKENIZER_FP,
        }
    finally:
        transport_test._close_all(clients, transport, root)
