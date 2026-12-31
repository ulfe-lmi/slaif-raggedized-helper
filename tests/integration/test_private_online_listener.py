"""Synthetic bounded witnesses for the private serving listener
establishment and accept layers (objective 014,
PAR-014-PRIVATE-SERVING-LISTENER-A and PAR-014-PRIVATE-SERVING-
ACCEPT-A).

Every witness is process-local: the real loopback listener with port
zero, the occupied-port bind fault, the stubbed listen fault, the
ordinary cleanup fault, the cleanup interruption and the double
interruption are synthetic loopback sockets or pure configuration
validation; the accept witnesses add the foreign or incomplete accept
listener, the malformed or spent accept end, the real timed-out wait,
the unrepresentable finite wait, the crossed end during timeout setup,
the wait-timeout setup fault, the ordinary accept fault, the
successful-state restore fault, the setup-delay wait governance, the
post-setup observation interruption, the crossed-end provisional peer,
the result-construction crossing and the accept interruption, all over
the same synthetic loopback fixture.  No deployed service, public
exposure, product runtime resource, key, corpus or GPU is touched;
the existing source and runtime resources stay outside this fixture.
Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import json
import socket
import threading
import time
from pathlib import Path

import pytest
from pydantic import ValidationError

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_online_listener as pol
from slaif_raggedized_helper.private_online_listener import (
    PEER_ACCEPTED,
    PEER_ACCEPT_TIMEOUT,
    ListenerBootstrapError,
    PrivatePeerAcceptError,
    accept_private_peer,
    bootstrap_private_listener,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
LOOPBACK = "127.0.0.1"


def listener_setup(**overrides) -> dict:
    node = {"host": LOOPBACK, "port": 0, "backlog": 64}
    node.update(overrides)
    return node


def base_config() -> dict:
    return {
        "schema_version": 1,
        "generator": {
            "context_expected_tokens": 4096,
            "output_reserve_tokens": 256,
            "deadline_seconds": 60,
        },
    }


def _write_config(tmp_path: Path, data: dict) -> Path:
    path = tmp_path / "listener-config.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


class _ConstructionWitness:
    """Records every socket construction while patched in; a construction
    attempt releases the fixed bootstrap refusal, never an ordinary
    error."""

    def __init__(self) -> None:
        self.constructed = 0

    def __call__(self, *args, **kwargs):
        self.constructed += 1
        raise ListenerBootstrapError("listener construction is not permitted here")


class _CountingSocket(socket.socket):
    """A real loopback socket that counts its owned cleanup."""

    closed = 0

    def close(self):
        type(self).closed += 1
        return super().close()


def _patch_socket_factory(monkeypatch, klass=None):
    if klass is None:
        klass = _CountingSocket
    klass.closed = 0
    monkeypatch.setattr(socket, "socket", klass)
    return klass


def _busy_loopback_port():
    """One owned real loopback port kept bound by the probe socket."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.bind((LOOPBACK, 0))
    return probe, probe.getsockname()[1]


# ---------------------------------------------------------------------------
# configuration: opt-in strict listener entry
# ---------------------------------------------------------------------------

def test_example_config_loads_with_no_listener_selected(monkeypatch):
    """The existing example configuration loads unchanged and selects no
    serving listener, and loading alone performs no socket operation."""
    witness = _ConstructionWitness()
    monkeypatch.setattr(socket, "socket", witness)
    config = cfg.load_config(REPO_ROOT / "config/examples/example-config.json")
    assert config.serving_listener is None
    assert witness.constructed == 0


@pytest.mark.parametrize("port, backlog", [(0, 1), (65535, 128), (8080, 1), (0, 128)])
def test_listener_config_accepts_exact_loopback_and_bounded_values(port, backlog):
    data = base_config()
    data["serving_listener"] = listener_setup(port=port, backlog=backlog)
    config = cfg.RaggedizedConfig.model_validate(data)
    assert config.serving_listener.host == LOOPBACK
    assert config.serving_listener.port == port
    assert config.serving_listener.backlog == backlog


@pytest.mark.parametrize(
    "host",
    [
        "localhost",
        "gateway.invalid",
        "127.0.0.2",
        "10.1.2.3",
        "0.0.0.0",
        "192.168.1.10",
        "::1",
        " 127.0.0.1",
    ],
)
def test_non_loopback_or_hostname_listener_refused_without_echo(tmp_path, host):
    data = base_config()
    data["serving_listener"] = listener_setup(host=host)
    with pytest.raises(cfg.ConfigLoadError) as excinfo:
        cfg.load_config(_write_config(tmp_path, data))
    rendered = str(excinfo.value)
    assert "127.0.0.1" in rendered  # the fixed template names the exact literal
    assert host not in rendered  # no supplied address value escapes


@pytest.mark.parametrize("host", [b"127.0.0.1", 127, 127.0, None, ["127.0.0.1"]])
def test_foreign_host_primitive_refused_at_typed_admission(host):
    """The exact string primitive of the loopback literal is re-admitted:
    a bytes-valued address or any other foreign primitive is refused."""
    data = base_config()
    data["serving_listener"] = listener_setup(host=host)
    with pytest.raises(ValidationError) as excinfo:
        cfg.RaggedizedConfig.model_validate(data)
    rendered = cfg.safe_validation_errors(excinfo.value)
    assert "127.0.0.1" in rendered
    assert "b'" not in rendered  # no primitive repr escapes


@pytest.mark.parametrize(
    "field, value",
    [
        ("port", "8080"),
        ("port", True),
        ("port", 8080.0),
        ("port", None),
        ("port", [8080]),
        ("port", -1),
        ("port", 65536),
        ("backlog", 0),
        ("backlog", 129),
        ("backlog", 1.5),
        ("backlog", "32"),
        ("backlog", False),
        ("backlog", None),
    ],
)
def test_wrong_numeric_primitives_refused_without_echo(tmp_path, field, value):
    data = base_config()
    data["serving_listener"] = listener_setup(**{field: value})
    with pytest.raises(cfg.ConfigLoadError) as excinfo:
        cfg.load_config(_write_config(tmp_path, data))
    assert str(value) not in str(excinfo.value)


def test_listener_entry_forbids_extra_fields(tmp_path):
    data = base_config()
    data["serving_listener"] = listener_setup(timeout=5)
    with pytest.raises(cfg.ConfigLoadError, match="timeout"):
        cfg.load_config(_write_config(tmp_path, data))


def test_invalid_listener_config_reaches_no_socket_construction(tmp_path, monkeypatch):
    """A refused listener configuration - and the pure loading path even
    for a valid one - reaches no socket construction."""
    witness = _ConstructionWitness()
    monkeypatch.setattr(socket, "socket", witness)

    data = base_config()
    data["serving_listener"] = listener_setup(host="localhost")
    with pytest.raises(cfg.ConfigLoadError):
        cfg.load_config(_write_config(tmp_path, data))
    assert witness.constructed == 0

    data["serving_listener"] = listener_setup()
    config = cfg.load_config(_write_config(tmp_path, data))
    assert config.serving_listener is not None
    assert witness.constructed == 0


# ---------------------------------------------------------------------------
# bootstrap: exact setup re-admission before any socket construction
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("host", "port", "backlog"),
    [
        ("localhost", 0, 64),
        ("127.0.0.2", 0, 64),
        ("10.0.0.5", 0, 64),
        (127, 0, 64),
        (127.0, 0, 64),
        (b"127.0.0.1", 0, 64),
        (None, 0, 64),
        (LOOPBACK, "8080", 64),
        (LOOPBACK, True, 64),
        (LOOPBACK, 8080.0, 64),
        (LOOPBACK, None, 64),
        (LOOPBACK, -1, 64),
        (LOOPBACK, 65536, 64),
        (LOOPBACK, 0, 0),
        (LOOPBACK, 0, 129),
        (LOOPBACK, 0, 1.5),
        (LOOPBACK, 0, "64"),
        (LOOPBACK, 0, False),
        (LOOPBACK, 0, None),
    ],
)
def test_foreign_or_incomplete_typed_setup_refused_before_socket(
    monkeypatch, host, port, backlog
):
    """The exact configured primitive is re-admitted before any socket
    construction; every foreign or incomplete setup keeps the fixed
    setup refusal with no socket."""
    witness = _ConstructionWitness()
    monkeypatch.setattr(socket, "socket", witness)
    with pytest.raises(ListenerBootstrapError):
        bootstrap_private_listener(host, port, backlog)
    assert witness.constructed == 0


def test_incomplete_typed_setup_shape_is_a_python_error(monkeypatch):
    witness = _ConstructionWitness()
    monkeypatch.setattr(socket, "socket", witness)
    with pytest.raises(TypeError):
        bootstrap_private_listener(LOOPBACK, 0)
    assert witness.constructed == 0


# ---------------------------------------------------------------------------
# bootstrap: real loopback establishment and handoff
# ---------------------------------------------------------------------------

def test_real_loopback_listener_handoff_with_one_ordinary_connection():
    """The normal synthetic fixture opens a real loopback listener with
    port zero, observes the assigned loopback port, establishes one
    ordinary connection through the returned listening socket, and the
    trusted caller closes both connection ends and the listener."""
    setup = cfg.PrivateListenerConfig.model_validate(listener_setup())
    listener = bootstrap_private_listener(setup.host, setup.port, setup.backlog)
    try:
        bound_host, assigned_port = listener.getsockname()[:2]
        assert bound_host == LOOPBACK
        assert 1 <= assigned_port <= 65535  # the OS-assigned test port
        client = socket.create_connection((LOOPBACK, assigned_port), timeout=5)
        try:
            accepted_box: dict = {}

            def _accept_once() -> None:
                accepted_box["pair"] = listener.accept()

            accepter = threading.Thread(target=_accept_once, daemon=True)
            accepter.start()
            accepter.join(timeout=5)
            assert not accepter.is_alive()  # the one ordinary connection arrived
            accepted, address = accepted_box["pair"]
            assert address[0] == LOOPBACK
            accepted.close()  # the trusted caller closes the accepted end
        finally:
            client.close()  # the trusted caller closes the client end
    finally:
        listener.close()  # the trusted caller closes the listener


def test_nonzero_configured_port_binds_that_exact_port():
    """A configured nonzero port binds that exact port before listen."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.bind((LOOPBACK, 0))
    wanted = probe.getsockname()[1]
    probe.close()
    setup = cfg.PrivateListenerConfig.model_validate(listener_setup(port=wanted))
    listener = bootstrap_private_listener(setup.host, setup.port, setup.backlog)
    try:
        assert listener.getsockname()[:2] == (LOOPBACK, wanted)
    finally:
        listener.close()


# ---------------------------------------------------------------------------
# bootstrap: partial setup keeps one cleanup and the fixed failure
# ---------------------------------------------------------------------------

def test_construction_fault_releases_fixed_failure_before_any_socket(monkeypatch):
    """A socket-construction fault stays inside the fixed ordinary
    failure boundary: the fixed bootstrap refusal carries no
    lower-level context, and no constructed socket exists to clean up."""

    def _fault(*args, **kwargs):
        raise OSError("synthetic construction fault")

    monkeypatch.setattr(socket, "socket", _fault)
    with pytest.raises(ListenerBootstrapError, match="construction") as excinfo:
        bootstrap_private_listener(LOOPBACK, 0, 64)
    assert excinfo.value.__cause__ is None  # no lower-level context


def test_bind_failure_releases_fixed_failure_with_exactly_one_cleanup(monkeypatch):
    klass = _patch_socket_factory(monkeypatch)
    probe, busy_port = _busy_loopback_port()
    try:
        with pytest.raises(ListenerBootstrapError, match="bind") as excinfo:
            bootstrap_private_listener(LOOPBACK, busy_port, 64)
        assert excinfo.value.__cause__ is None  # no lower-level context
        assert klass.closed == 1  # exactly one cleanup
    finally:
        probe.close()


class _ListenFaultSocket(_CountingSocket):
    def listen(self, backlog):
        raise OSError("synthetic listen fault")


def test_listen_failure_releases_fixed_failure_with_exactly_one_cleanup(monkeypatch):
    klass = _patch_socket_factory(monkeypatch, _ListenFaultSocket)
    with pytest.raises(ListenerBootstrapError, match="listen") as excinfo:
        bootstrap_private_listener(LOOPBACK, 0, 64)
    assert excinfo.value.__cause__ is None  # no lower-level context
    assert klass.closed == 1  # exactly one cleanup after the real bind


class _CleanupFaultSocket(_CountingSocket):
    def listen(self, backlog):
        raise OSError("synthetic listen fault")

    def close(self):
        type(self).closed += 1
        raise OSError("synthetic cleanup fault")


def test_ordinary_cleanup_fault_preserves_the_in_flight_fixed_failure(monkeypatch):
    """The one cleanup attempt is retained; an ordinary cleanup fault
    keeps the in-flight fixed failure instead of replacing it."""
    klass = _patch_socket_factory(monkeypatch, _CleanupFaultSocket)
    with pytest.raises(ListenerBootstrapError, match="listen"):
        bootstrap_private_listener(LOOPBACK, 0, 64)
    assert klass.closed == 1


# ---------------------------------------------------------------------------
# bootstrap: interruption identity survives the one cleanup
# ---------------------------------------------------------------------------

class _InterruptedCleanupSocket(_CountingSocket):
    def listen(self, backlog):
        raise OSError("synthetic listen fault")

    def close(self):
        type(self).closed += 1
        raise KeyboardInterrupt("cleanup-interruption")


def test_cleanup_interruption_without_primary_preserves_its_identity(monkeypatch):
    """With no primary setup interruption, the cleanup interruption is
    the primary interruption and keeps its identity after the one
    cleanup attempt."""
    klass = _patch_socket_factory(monkeypatch, _InterruptedCleanupSocket)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        bootstrap_private_listener(LOOPBACK, 0, 64)
    assert str(excinfo.value) == "cleanup-interruption"
    assert klass.closed == 1


class _InterruptedBindSocket(_CountingSocket):
    def bind(self, address):
        raise KeyboardInterrupt("primary-setup-interruption")


def test_setup_interruption_preserves_original_identity(monkeypatch):
    klass = _patch_socket_factory(monkeypatch, _InterruptedBindSocket)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        bootstrap_private_listener(LOOPBACK, 0, 64)
    assert str(excinfo.value) == "primary-setup-interruption"
    assert klass.closed == 1


class _DoubleInterruptionSocket(_CountingSocket):
    def bind(self, address):
        raise KeyboardInterrupt("primary-setup-interruption")

    def close(self):
        type(self).closed += 1
        raise KeyboardInterrupt("cleanup-interruption")


def test_double_interruption_preserves_the_primary_interruption_identity(monkeypatch):
    """The double-interruption witness keeps the primary setup
    interruption identity: the cleanup's own interruption never replaces
    it, and the one cleanup attempt is retained."""
    klass = _patch_socket_factory(monkeypatch, _DoubleInterruptionSocket)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        bootstrap_private_listener(LOOPBACK, 0, 64)
    assert str(excinfo.value) == "primary-setup-interruption"
    assert klass.closed == 1


class _BaseExceptionInterruption(BaseException):
    """A non-Exception setup interruption (not KI/SystemExit)."""


class _NonExceptionPrimarySocket(_CountingSocket):
    def bind(self, address):
        raise _BaseExceptionInterruption("primary-setup-interruption")

    def close(self):
        type(self).closed += 1
        raise KeyboardInterrupt("cleanup-interruption")


def test_non_exception_primary_interruption_preserves_original_identity(monkeypatch):
    """Any non-Exception BaseException is the primary setup
    interruption: the cleanup's own interruption never replaces the
    original identity, and the one cleanup attempt is retained."""
    klass = _patch_socket_factory(monkeypatch, _NonExceptionPrimarySocket)
    with pytest.raises(_BaseExceptionInterruption) as excinfo:
        bootstrap_private_listener(LOOPBACK, 0, 64)
    assert str(excinfo.value) == "primary-setup-interruption"
    assert klass.closed == 1


# ---------------------------------------------------------------------------
# accept: one bounded accepted-socket handoff under the supplied end
# ---------------------------------------------------------------------------

def test_real_loopback_accept_handoff_retains_exact_original_timeout():
    """The ordinary synthetic fixture opens the existing private listener
    with explicit port zero, starts one local peer and witnesses one
    complete accepted-socket handoff under the supplied end: the listener
    remains usable and retains its exact original timeout state, the
    accepted socket is connected and transferred once, and the scope
    reads no request bytes and starts no second accept."""
    listener = bootstrap_private_listener(LOOPBACK, 0, 64)
    try:
        listener.settimeout(1.25)  # the exact original timeout state
        client = socket.create_connection((LOOPBACK, listener.getsockname()[1]), timeout=5)
        peer = None
        try:
            result = accept_private_peer(listener, time.monotonic() + 5.0)
            assert result.outcome == PEER_ACCEPTED
            peer = result.peer
            assert peer is not None
            assert peer.getpeername()[0] == LOOPBACK  # the accepted end is connected
            assert peer.fileno() >= 0  # the module keeps no closed alias of it
            assert listener.gettimeout() == 1.25  # the exact original timeout retained
            assert listener.fileno() >= 0  # the listener remains usable
            assert listener.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)
        finally:
            if peer is not None:
                peer.close()  # the trusted caller closes the accepted end
            client.close()  # the trusted caller closes the client end
    finally:
        listener.close()  # the trusted caller closes the listener


def test_foreign_or_incomplete_accept_listener_refused_before_wait():
    """The listener shape, exact local address and listening state are
    confirmed before waiting; every foreign or incomplete listener keeps
    the fixed accept refusal with no wait and no timeout mutation."""
    closed = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    closed.close()
    foreign_address = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    foreign_address.bind(("127.0.0.2", 0))
    foreign_address.listen(1)
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.bind((LOOPBACK, 0))
    probe.listen(1)
    connected = socket.create_connection((LOOPBACK, probe.getsockname()[1]), timeout=5)
    inet6 = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
    inet6.bind(("::1", 0))
    inet6.listen(1)
    to_close = [foreign_address, probe, connected, inet6]
    try:
        for kind, listener in (
            ("not-a-socket", object()),
            ("closed", closed),
            ("foreign-address", foreign_address),
            ("not-listening", connected),
            ("inet6", inet6),
        ):
            if kind in ("foreign-address", "not-listening", "inet6"):
                listener.settimeout(1.25)
            with pytest.raises(PrivatePeerAcceptError):
                accept_private_peer(listener, time.monotonic() + 5.0)
            if kind in ("foreign-address", "not-listening", "inet6"):
                assert listener.gettimeout() == 1.25  # no wait was opened
    finally:
        for listener in to_close:
            if listener.fileno() >= 0:
                listener.close()


@pytest.mark.parametrize("end", ["soon", True, 5, float("inf"), float("nan"), None])
def test_malformed_accept_end_refused_before_wait(end):
    """The separate end is re-admitted field for field: a non-exact-
    finite monotonic end keeps the fixed accept refusal with no wait
    and no timeout mutation."""
    listener = bootstrap_private_listener(LOOPBACK, 0, 64)
    try:
        listener.settimeout(1.25)
        with pytest.raises(PrivatePeerAcceptError):
            accept_private_peer(listener, end)
        assert listener.gettimeout() == 1.25  # no wait was opened
    finally:
        listener.close()


def test_spent_accept_end_refused_before_wait():
    """An absolute end that has already been spent - including the exact
    boundary - keeps the fixed accept refusal with no wait and no
    timeout mutation."""
    listener = bootstrap_private_listener(LOOPBACK, 0, 64)
    try:
        listener.settimeout(1.25)
        with pytest.raises(PrivatePeerAcceptError):
            accept_private_peer(listener, time.monotonic() - 1.0)
        boundary = time.monotonic()
        with pytest.raises(PrivatePeerAcceptError):
            accept_private_peer(listener, boundary)
        assert listener.gettimeout() == 1.25  # no wait was opened
    finally:
        listener.close()


def test_unrepresentable_finite_wait_keeps_the_fixed_setup_refusal():
    """An exact finite end whose remaining interval is outside the
    platform time range keeps the fixed setup refusal with no
    lower-level context; the one restoration attempt is retained, the
    exact original timeout state is restored, and the listener stays
    caller-owned and unclosed."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    wrapper = _wrap_listener(base, _WrappedListener)
    wrapper.settimeout(0.5)  # the exact original timeout state
    wrapper.settimeout_calls = 0  # count only the operation's settimeout calls
    try:
        with pytest.raises(PrivatePeerAcceptError, match="could not be set") as excinfo:
            accept_private_peer(wrapper, time.monotonic() + 1e30)
        assert excinfo.value.__cause__ is None  # no lower-level context
        assert wrapper.settimeout_calls == 2  # exactly one restoration attempt
        assert wrapper.gettimeout() == 0.5  # the exact original timeout state restored
        assert wrapper.fileno() >= 0  # the listener stays caller-owned and unclosed
    finally:
        wrapper.close()


def test_timed_out_wait_returns_fixed_typed_outcome_and_restores_timeout():
    """Readiness with no accepted peer: the timed-out wait returns the
    fixed typed outcome with no peer, the one restoration attempt
    retained the exact original timeout state, and the listener stays
    caller-owned and usable."""
    listener = bootstrap_private_listener(LOOPBACK, 0, 64)
    try:
        listener.settimeout(0.5)  # the exact original timeout state
        result = accept_private_peer(listener, time.monotonic() + 0.2)
        assert result.outcome == PEER_ACCEPT_TIMEOUT
        assert result.peer is None  # no accepted peer was handed off
        assert listener.gettimeout() == 0.5  # one restoration attempt retained
        assert listener.fileno() >= 0  # the listener stays caller-owned
        assert listener.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)  # still usable
    finally:
        listener.close()


class _WrappedListener(socket.socket):
    """A real loopback listener taking ownership of an existing
    listener's descriptor so a fixture can interpose accept or
    restoration behaviour, counting every settimeout call."""

    def __init__(self, fileno):
        super().__init__(socket.AF_INET, socket.SOCK_STREAM, 0, fileno)
        self.settimeout_calls = 0

    def settimeout(self, value):
        self.settimeout_calls += 1
        return super().settimeout(value)


def _wrap_listener(listener, factory):
    fd = listener.detach()
    return factory(fd)


class _CountingPeer(socket.socket):
    """A real accepted-end socket that counts its owned cleanup."""

    closed = 0

    def __init__(self, fileno):
        super().__init__(socket.AF_INET, socket.SOCK_STREAM, 0, fileno)

    def close(self):
        type(self).closed += 1
        return super().close()


class _FaultPeer(socket.socket):
    """An accepted-end peer whose one owned close reports an ordinary
    fault after closing the real descriptor."""

    closed = 0

    def __init__(self, fileno):
        super().__init__(socket.AF_INET, socket.SOCK_STREAM, 0, fileno)

    def close(self):
        type(self).closed += 1
        try:
            super().close()
        finally:
            raise OSError("synthetic peer cleanup fault")


class _InterruptedPeer(socket.socket):
    """An accepted-end peer whose one owned close reports an
    interruption after closing the real descriptor."""

    closed = 0

    def __init__(self, fileno):
        super().__init__(socket.AF_INET, socket.SOCK_STREAM, 0, fileno)

    def close(self):
        type(self).closed += 1
        super().close()
        raise KeyboardInterrupt("peer-cleanup-interruption")


class _AcceptFaultListener(_WrappedListener):
    def accept(self):
        raise OSError("synthetic accept fault")


class _SetupFaultListener(_WrappedListener):
    """A loopback listener whose wait-timeout setup changes the timeout
    state and then reports an ordinary fault."""

    def __init__(self, fileno):
        super().__init__(fileno)
        self.fault_armed = False

    def settimeout(self, value):
        self.settimeout_calls += 1
        if self.fault_armed:
            self.fault_armed = False
            socket.socket.settimeout(self, value)  # the timeout state is changed
            raise OSError("synthetic setup fault")
        return socket.socket.settimeout(self, value)


class _RestoreFaultListener(_WrappedListener):
    """A loopback listener whose one restoration of the exact original
    timeout state reports an ordinary fault."""

    def __init__(self, fileno):
        super().__init__(fileno)
        self.restore_armed = False

    def settimeout(self, value):
        self.settimeout_calls += 1
        if self.restore_armed and value == 0.5:  # the restoration of the exact original state
            raise OSError("synthetic restore fault")
        return socket.socket.settimeout(self, value)


class _RestoreFaultPeerWrappingListener(_RestoreFaultListener):
    """A loopback listener combining the ordinary restore fault with the
    fixture accepted-end peer."""

    def __init__(self, fileno, peer_klass=_CountingPeer):
        super().__init__(fileno)
        self._peer_klass = peer_klass

    def accept(self):
        real_peer, address = super().accept()
        fd = real_peer.detach()
        return self._peer_klass(fd), address


class _InterruptedAcceptListener(_WrappedListener):
    def accept(self):
        raise _BaseExceptionInterruption("primary-setup-interruption")


class _DoubleInterruptionAcceptListener(_InterruptedAcceptListener):
    """The accept interruption plus an interrupted restoration of the
    exact original timeout state."""

    def __init__(self, fileno):
        super().__init__(fileno)
        self.restore_armed = False

    def settimeout(self, value):
        self.settimeout_calls += 1
        if self.restore_armed and value == 0.5:  # the restoration of the exact original state
            raise KeyboardInterrupt("cleanup-interruption")
        return socket.socket.settimeout(self, value)


class _CrossingAcceptListener(_WrappedListener):
    """A loopback listener whose accept call crosses the fake clock past
    the supplied end and returns the fixture accepted-end peer."""

    def __init__(self, fileno, clock, peer_klass=_CountingPeer):
        super().__init__(fileno)
        self._clock = clock
        self._peer_klass = peer_klass

    def accept(self):
        self._clock["t"] += 0.2
        real_peer, address = super().accept()
        fd = real_peer.detach()
        return self._peer_klass(fd), address


class _PeerWrappingAcceptListener(_WrappedListener):
    """A loopback listener whose accept returns the fixture accepted-end
    peer over the real accepted descriptor."""

    def __init__(self, fileno, peer_klass=_CountingPeer):
        super().__init__(fileno)
        self._peer_klass = peer_klass

    def accept(self):
        real_peer, address = super().accept()
        fd = real_peer.detach()
        return self._peer_klass(fd), address


def _fake_clock(monkeypatch):
    clock = {"t": time.monotonic()}
    monkeypatch.setattr(pol.time, "monotonic", lambda: clock["t"])
    return clock


def test_ordinary_accept_fault_releases_fixed_failure_with_one_restoration():
    """An ordinary accept failure releases one fixed content-free typed
    failure with no lower-level context; the one restoration attempt
    retained the exact original timeout state, and the listener stays
    caller-owned and unclosed."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    wrapper = _wrap_listener(base, _AcceptFaultListener)
    wrapper.settimeout(0.5)  # the exact original timeout state
    wrapper.settimeout_calls = 0  # count only the operation's settimeout calls
    client = socket.create_connection((LOOPBACK, wrapper.getsockname()[1]), timeout=5)
    try:
        with pytest.raises(PrivatePeerAcceptError, match="accept failed") as excinfo:
            accept_private_peer(wrapper, time.monotonic() + 5.0)
        assert excinfo.value.__cause__ is None  # no lower-level context
        assert wrapper.settimeout_calls == 2  # one timeout mutation, one restoration attempt
        assert wrapper.gettimeout() == 0.5
        assert wrapper.fileno() >= 0  # the listener stays caller-owned and unclosed
    finally:
        client.close()
        wrapper.close()


def test_setup_fault_releases_fixed_failure_with_one_restoration():
    """A wait-timeout setup fault that changed the timeout state releases
    one fixed content-free typed failure with no lower-level context;
    the one restoration attempt, armed before the timeout mutation,
    retained the exact original timeout state, and the listener stays
    caller-owned and unclosed."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    wrapper = _wrap_listener(base, _SetupFaultListener)
    wrapper.settimeout(0.5)  # the exact original timeout state
    wrapper.fault_armed = True
    wrapper.settimeout_calls = 0  # count only the operation's settimeout calls
    try:
        with pytest.raises(PrivatePeerAcceptError, match="could not be set") as excinfo:
            accept_private_peer(wrapper, time.monotonic() + 5.0)
        assert excinfo.value.__cause__ is None  # no lower-level context
        assert wrapper.settimeout_calls == 2  # exactly one restoration attempt
        assert wrapper.gettimeout() == 0.5  # the changed timeout state restored
        assert wrapper.fileno() >= 0  # the listener stays caller-owned and unclosed
    finally:
        wrapper.close()


class _SetupCrossingListener(_WrappedListener):
    """A loopback listener whose timeout setup crosses the fake clock
    past the supplied end, counting every accept call."""

    def __init__(self, fileno, clock):
        super().__init__(fileno)
        self._clock = clock
        self.cross_armed = False
        self.accept_calls = 0

    def settimeout(self, value):
        self.settimeout_calls += 1
        if self.cross_armed:
            self.cross_armed = False
            self._clock["t"] += 0.2  # the end crosses during timeout setup
        return socket.socket.settimeout(self, value)

    def accept(self):
        self.accept_calls += 1
        return super().accept()


def test_setup_crossing_leaves_the_queued_peer_untouched(monkeypatch):
    """The original end crossing during timeout setup: the end is
    re-checked before opening the accept wait, the real queued peer is
    left untouched with no accept call, the one restoration attempt
    retained the exact original timeout state, and the fixed spent
    refusal is released."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    client = socket.create_connection((LOOPBACK, base.getsockname()[1]), timeout=5)
    try:
        clock = _fake_clock(monkeypatch)
        end = clock["t"] + 0.1
        wrapper = _wrap_listener(base, lambda fd: _SetupCrossingListener(fd, clock))
        wrapper.settimeout(0.5)  # the exact original timeout state
        wrapper.cross_armed = True
        wrapper.settimeout_calls = 0  # count only the operation's settimeout calls
        with pytest.raises(PrivatePeerAcceptError, match="spent"):
            accept_private_peer(wrapper, end)
        assert wrapper.accept_calls == 0  # the accept wait was never opened
        assert wrapper.settimeout_calls == 2  # exactly one restoration attempt
        assert wrapper.gettimeout() == 0.5  # the exact original timeout state restored
        assert wrapper.fileno() >= 0  # the listener stays caller-owned and unclosed
    finally:
        client.close()
        wrapper.close()


class _SetupDelayListener(_WrappedListener):
    """A loopback listener whose timeout setup consumes part of the
    remaining interval, recording the socket wait the accept call
    opens."""

    def __init__(self, fileno, clock):
        super().__init__(fileno)
        self._clock = clock
        self.opened_wait = None

    def settimeout(self, value):
        self.settimeout_calls += 1
        if self.settimeout_calls == 1:
            self._clock["t"] += 2.0  # setup consumes part of the remaining interval
        return socket.socket.settimeout(self, value)

    def accept(self):
        self.opened_wait = self.gettimeout()
        return super().accept()


def test_setup_delay_wait_is_governed_by_the_original_end(monkeypatch):
    """The clock advancing from 100.0 to 102.0 during timeout setup
    with the end at 103.0: the bounded readiness wait is derived from
    the original end after setup, so the original end governs the wait
    after setup has consumed part of the remaining interval, and no
    second relative timeout mutation opens the accept wait."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    client = socket.create_connection((LOOPBACK, base.getsockname()[1]), timeout=5)
    peer = None
    seen = {}
    real_select = pol.select.select

    def _observing_select(readable, writable, exceptional, timeout=None):
        seen["timeout"] = timeout
        return real_select(readable, writable, exceptional, timeout)

    monkeypatch.setattr(pol.select, "select", _observing_select)
    try:
        clock = {"t": 100.0}
        monkeypatch.setattr(pol.time, "monotonic", lambda: clock["t"])
        wrapper = _wrap_listener(base, lambda fd: _SetupDelayListener(fd, clock))
        result = accept_private_peer(wrapper, 103.0)
        assert result.outcome == PEER_ACCEPTED
        peer = result.peer
        assert peer is not None
        assert seen["timeout"] == 1.0  # the original end governs the readiness wait
        assert wrapper.opened_wait == 0.0  # the accept wait is nonblocking
        assert wrapper.settimeout_calls == 2  # one timeout mutation, one restoration attempt
    finally:
        if peer is not None:
            peer.close()
        client.close()
        wrapper.close()


def test_post_setup_observation_interruption_restores_once_and_propagates(monkeypatch):
    """A synthetic interruption on the post-setup observation, after the
    timeout change: the original interruption propagates by identity,
    and the one restoration attempt retained the exact original timeout
    state."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    wrapper = _wrap_listener(base, _WrappedListener)
    wrapper.settimeout(0.75)  # the exact original timeout state
    wrapper.settimeout_calls = 0  # count only the operation's settimeout calls
    end = time.monotonic() + 5.0
    calls = {"n": 0}
    real_monotonic = time.monotonic  # the unpatched clock, captured before patching

    def _interrupting_observation():
        calls["n"] += 1
        if calls["n"] == 3:  # the post-setup observation, after the timeout change
            raise KeyboardInterrupt("post-setup-interruption")
        return real_monotonic()

    monkeypatch.setattr(pol.time, "monotonic", _interrupting_observation)
    try:
        with pytest.raises(KeyboardInterrupt) as excinfo:
            accept_private_peer(wrapper, end)
        assert str(excinfo.value) == "post-setup-interruption"
        assert wrapper.settimeout_calls == 2  # one timeout mutation, one restoration attempt
        assert wrapper.gettimeout() == 0.75  # the exact original timeout state restored
        assert wrapper.fileno() >= 0  # the listener stays caller-owned and unclosed
    finally:
        wrapper.close()


def test_timeout_restore_fault_keeps_the_typed_timeout_outcome():
    """The one restoration after a real timed-out wait reports an
    ordinary fault; the fault keeps the fixed typed timeout outcome
    instead of replacing it."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    wrapper = _wrap_listener(base, _RestoreFaultListener)
    wrapper.settimeout(0.5)  # the exact original timeout state
    wrapper.restore_armed = True
    wrapper.settimeout_calls = 0  # count only the operation's settimeout calls
    try:
        result = accept_private_peer(wrapper, time.monotonic() + 0.2)  # a real timed-out wait
        assert result.outcome == PEER_ACCEPT_TIMEOUT
        assert result.peer is None
        assert wrapper.settimeout_calls == 2  # one timeout mutation, one restoration attempt
        assert wrapper.fileno() >= 0
    finally:
        wrapper.close()


def test_success_restore_fault_withholds_the_peer_and_closes_it_once():
    """The one restoration after a successful accept reports an ordinary
    fault: the fixed refusal is released with no lower-level context,
    the provisional peer is withheld and closed exactly once, no usable
    peer escapes, and the listener stays caller-owned and unclosed."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    _CountingPeer.closed = 0
    wrapper = _wrap_listener(base, _RestoreFaultPeerWrappingListener)
    wrapper.settimeout(0.5)  # the exact original timeout state
    wrapper.restore_armed = True
    wrapper.settimeout_calls = 0  # count only the operation's settimeout calls
    client = socket.create_connection((LOOPBACK, wrapper.getsockname()[1]), timeout=5)
    try:
        with pytest.raises(PrivatePeerAcceptError, match="could not be restored") as excinfo:
            accept_private_peer(wrapper, time.monotonic() + 5.0)
        assert excinfo.value.__cause__ is None  # no lower-level context
        assert wrapper.settimeout_calls == 2  # one timeout mutation, one restoration attempt
        assert _CountingPeer.closed == 1  # the provisional peer is closed exactly once
        assert wrapper.fileno() >= 0  # the listener stays caller-owned and unclosed
    finally:
        client.close()
        wrapper.close()


def test_crossed_end_closes_the_provisional_peer_exactly_once(monkeypatch):
    """The provisional peer crosses the end after the accept call and
    before handoff: the peer is closed exactly once, no usable peer is
    released, and the crossed original end keeps the fixed failure."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    client = socket.create_connection((LOOPBACK, base.getsockname()[1]), timeout=5)
    try:
        clock = _fake_clock(monkeypatch)
        end = clock["t"] + 0.1
        _CountingPeer.closed = 0
        wrapper = _wrap_listener(base, lambda fd: _CrossingAcceptListener(fd, clock))
        with pytest.raises(PrivatePeerAcceptError, match="crossed"):
            accept_private_peer(wrapper, end)
        assert _CountingPeer.closed == 1  # the provisional peer is closed exactly once
        assert wrapper.fileno() >= 0  # the listener stays caller-owned and unclosed
    finally:
        client.close()
        wrapper.close()


def test_result_construction_crossing_withholds_the_peer(monkeypatch):
    """The original end crossing while the outward result is being
    constructed: the final clock observation immediately before handoff
    catches it, the prospective result is withheld, and the provisional
    peer is closed exactly once."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    client = socket.create_connection((LOOPBACK, base.getsockname()[1]), timeout=5)
    try:
        clock = _fake_clock(monkeypatch)
        end = clock["t"] + 0.1
        _CountingPeer.closed = 0
        real_result = pol.PrivatePeerAcceptResult

        def _crossing_result(*args, **kwargs):
            clock["t"] += 0.2
            return real_result(*args, **kwargs)

        monkeypatch.setattr(pol, "PrivatePeerAcceptResult", _crossing_result)
        wrapper = _wrap_listener(base, _PeerWrappingAcceptListener)
        with pytest.raises(PrivatePeerAcceptError, match="crossed"):
            accept_private_peer(wrapper, end)
        assert _CountingPeer.closed == 1  # the provisional peer is closed exactly once
        assert wrapper.fileno() >= 0  # the listener stays caller-owned and unclosed
    finally:
        client.close()
        wrapper.close()


def test_crossed_end_peer_cleanup_fault_keeps_the_fixed_failure(monkeypatch):
    """The provisional peer's one owned close reports an ordinary
    cleanup fault after the end crossed: the fault keeps the in-flight
    fixed failure instead of replacing it, and the peer is closed
    exactly once."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    client = socket.create_connection((LOOPBACK, base.getsockname()[1]), timeout=5)
    try:
        clock = _fake_clock(monkeypatch)
        end = clock["t"] + 0.1
        _FaultPeer.closed = 0
        wrapper = _wrap_listener(base, lambda fd: _CrossingAcceptListener(fd, clock, _FaultPeer))
        with pytest.raises(PrivatePeerAcceptError, match="crossed") as excinfo:
            accept_private_peer(wrapper, end)
        assert isinstance(excinfo.value, PrivatePeerAcceptError)
        assert _FaultPeer.closed == 1  # the one owned close was attempted
        assert wrapper.fileno() >= 0
    finally:
        client.close()
        wrapper.close()


def test_accept_interruption_preserves_original_identity():
    """A non-Exception interruption at the accept call keeps its original
    identity after the one restoration attempt."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    wrapper = _wrap_listener(base, _InterruptedAcceptListener)
    wrapper.settimeout(0.5)  # the exact original timeout state
    wrapper.settimeout_calls = 0  # count only the operation's settimeout calls
    client = socket.create_connection((LOOPBACK, wrapper.getsockname()[1]), timeout=5)
    try:
        with pytest.raises(_BaseExceptionInterruption) as excinfo:
            accept_private_peer(wrapper, time.monotonic() + 5.0)
        assert str(excinfo.value) == "primary-setup-interruption"
        assert wrapper.settimeout_calls == 2  # one timeout mutation, one restoration attempt
        assert wrapper.fileno() >= 0
    finally:
        client.close()
        wrapper.close()


def test_double_interruption_preserves_the_primary_accept_identity():
    """The accept interruption plus an interrupted restoration keeps the
    primary interruption identity: the restoration's own interruption
    never replaces it, and the one restoration attempt is retained."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    wrapper = _wrap_listener(base, _DoubleInterruptionAcceptListener)
    wrapper.settimeout(0.5)  # the exact original timeout state
    wrapper.restore_armed = True
    wrapper.settimeout_calls = 0  # count only the operation's settimeout calls
    client = socket.create_connection((LOOPBACK, wrapper.getsockname()[1]), timeout=5)
    try:
        with pytest.raises(_BaseExceptionInterruption) as excinfo:
            accept_private_peer(wrapper, time.monotonic() + 5.0)
        assert str(excinfo.value) == "primary-setup-interruption"
        assert wrapper.settimeout_calls == 2  # one timeout mutation, one restoration attempt
        assert wrapper.fileno() >= 0
    finally:
        client.close()
        wrapper.close()


def test_peer_cleanup_interruption_without_primary_preserves_its_identity(monkeypatch):
    """With no primary accept interruption, the provisional peer's
    cleanup interruption is the primary interruption and keeps its
    identity after the one owned close."""
    base = bootstrap_private_listener(LOOPBACK, 0, 64)
    client = socket.create_connection((LOOPBACK, base.getsockname()[1]), timeout=5)
    try:
        clock = _fake_clock(monkeypatch)
        end = clock["t"] + 0.1
        _InterruptedPeer.closed = 0
        wrapper = _wrap_listener(
            base, lambda fd: _CrossingAcceptListener(fd, clock, _InterruptedPeer)
        )
        with pytest.raises(KeyboardInterrupt) as excinfo:
            accept_private_peer(wrapper, end)
        assert str(excinfo.value) == "peer-cleanup-interruption"
        assert _InterruptedPeer.closed == 1
        assert wrapper.fileno() >= 0
    finally:
        client.close()
        wrapper.close()
