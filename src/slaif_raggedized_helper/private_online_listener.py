"""Explicit private loopback bind/listen/accept owner for the first
private serving listener (objective 014, PAR-014-PRIVATE-SERVING-
LISTENER-A and PAR-014-PRIVATE-SERVING-ACCEPT-A).

One bounded establishment step between the reviewed private listener
configuration and the later serving process owner: it re-admits the
exact owned typed setup - the literal 127.0.0.1 local address, the
exact integer port in 0..65535 (zero requests an
operating-system-selected test port) and the exact integer backlog in
1..128 - before any socket construction, binds the exact configured
local address before listen, applies the finite backlog and hands the
successfully listening socket to its trusted caller.  The caller owns
acceptance and closure after the handoff (architecture A13.1 private
start, A19.5 finite limits and exactly-once release, A20.1/A20.3
validated configuration and explicit socket limits).  One bounded
accept step then sits between the established listener and the
process owner: it re-admits the caller-owned loopback listening
socket - stream shape, exact 127.0.0.1 local address and listening
state - and a separate trusted finite absolute monotonic accept end
before any wait; the accept end governs the listener wait only and
does not create the subsequent request's operation end.  The listener
stays caller-owned on every outcome with no implicit bind or close at
this boundary, the single nonblocking timeout mutation receives
exactly one restoration attempt, armed before the timeout mutation
itself, the bounded readiness wait is derived from the original end
so the original end governs the wait without a second relative
timeout mutation, and a newly accepted peer stays locally owned
until a
successful once-transfer handoff gated by a final end observation
immediately before the outward result leaves the owner
(architecture A13.1 private start, A16.4 bounded error contract,
A19.5 finite limits and exactly-once release, A20.3 explicit socket
limits).  The owner carries no request, profile, readiness or
transport work; those proceed in their own scopes.

Safety structure:

1. the setup is re-admitted field for field before any socket is
   constructed: a foreign host (hostname, other address or wrong
   type), a non-exact-integer or out-of-range port, or a
   non-exact-integer or out-of-range backlog keeps the fixed setup
   refusal with no socket construction;
2. the bind happens on the exact configured local address before
   listen, and the backlog is the admitted finite bound, so the bound
   the operator declared is the bound the kernel receives;
3. the owner retains rollback ownership until handoff: exactly one
   close of the constructed socket on every partial-setup outcome,
   before the fixed failure or the interruption leaves the owner, and
   the one cleanup attempt is always retained;
4. a socket-construction, bind or listen failure releases one fixed
   content-free typed failure (``ListenerBootstrapError``) with no
   lower-level exception context, and no host, port, backlog or
   address value escapes;
5. a setup interruption - any non-Exception BaseException - preserves
   its original (primary) identity after the one cleanup: if the one
   cleanup itself also reports an interruption, the primary setup
   interruption identity is preserved and never replaced by the
   cleanup's, while an interruption over an in-flight ordinary
   failure keeps its own identity; an ordinary cleanup fault keeps
   the in-flight fixed failure or interruption instead of replacing
   it.

6. the accept listener and its separate end are re-admitted before
   any wait: the listener stream shape, the exact loopback local
   address and the listening state, and an exact finite absolute
   monotonic end that has not already been spent; a foreign or
   incomplete listener, or a foreign or spent end, keeps the fixed
   accept refusal with no wait and no timeout mutation; the freshly
   sampled positive remaining duration is admitted before the timeout
   mutation and the original end is re-checked before the accept wait
   is opened, so a crossed end - even between admission and setup -
   keeps the fixed spent refusal with no accept call and a queued
   peer untouched;
7. the temporarily changed listener timeout receives exactly one
   restoration attempt on every outcome, armed before each timeout
   mutation: the wait opened by the accept call is re-derived from the
   original end after setup, so the original end governs the wait even
   after setup has consumed part of the remaining interval, and a
   post-setup interruption keeps its identity with the one restoration
   attempt; an unrepresentable finite wait - one outside the platform
   socket timeout range - stays inside the fixed setup refusal with no
   lower-level context, on a wait-fault outcome the in-flight fixed
   failure or interruption stands over an ordinary restoration fault,
   and on the successful outcome an ordinary restoration fault
   withholds the provisional peer with the fixed refusal;
8. the prospective result is constructed inside the owned peer span
   and the original end is re-observed immediately before handoff: a
   timed-out wait returns the fixed typed timeout result with no
   peer, and a crossed original end or an ordinary setup or accept
   failure releases one fixed content-free typed failure
   (``PrivatePeerAcceptError``) with no lower-level exception context
   and no listener, end or address value escaping;
9. a provisional peer - between the accept call and a successful
   handoff - is closed exactly once with no usable peer released on
   every withheld outcome, and the original non-Exception
   interruption keeps its (primary) identity across the one owned
   cleanup: a cleanup-only interruption over an in-flight fixed
   failure keeps its own identity, and an ordinary cleanup fault
   keeps the in-flight fixed failure.

All synthetic and offline: the bounded witnesses run on process-local
loopback sockets only.  No deployed service, public exposure, GPU or
readiness qualification is established.  Baseline NOT_RUN. DHA NONE.
"""
from __future__ import annotations

import math
import select
import socket
import time
from dataclasses import dataclass

EXACT_LOOPBACK_HOST = "127.0.0.1"
PORT_MIN = 0
PORT_MAX = 65535
BACKLOG_MIN = 1
BACKLOG_MAX = 128

PEER_ACCEPTED = "peer-accepted"
PEER_ACCEPT_TIMEOUT = "peer-accept-timeout"


class ListenerBootstrapError(RuntimeError):
    """One fixed content-free refusal of the private listener bootstrap."""


class PrivatePeerAcceptError(RuntimeError):
    """One fixed content-free refusal of the private peer accept step."""


@dataclass(frozen=True)
class PrivatePeerAcceptResult:
    """The fixed content-free accept outcome.

    ``outcome`` is one fixed token; ``peer`` carries the accepted
    socket exactly once, on a successful handoff only.
    """

    outcome: str
    peer: socket.socket | None


def _admit_setup(host: object, port: object, backlog: object) -> None:
    """Re-admit the exact owned typed setup before any socket work."""
    if type(host) is not str or host != EXACT_LOOPBACK_HOST:
        raise ListenerBootstrapError("listener host is not the exact loopback literal")
    if type(port) is not int or not PORT_MIN <= port <= PORT_MAX:
        raise ListenerBootstrapError("listener port is not an exact integer in the owned range")
    if type(backlog) is not int or not BACKLOG_MIN <= backlog <= BACKLOG_MAX:
        raise ListenerBootstrapError(
            "listener backlog is not an exact integer in the owned bound"
        )


def _rollback_once(sock: socket.socket, failure: BaseException) -> None:
    """Exactly one cleanup of the partially owned socket.

    An ordinary cleanup fault never replaces the in-flight fixed
    failure or interruption.  When the one cleanup itself reports an
    interruption: a primary setup interruption - any non-Exception
    BaseException - keeps its original identity over the cleanup's,
    while a cleanup interruption over an in-flight ordinary failure
    keeps its own identity.
    """
    try:
        sock.close()
    except BaseException as cleanup_fault:
        if isinstance(cleanup_fault, Exception):
            return  # an ordinary cleanup fault keeps the in-flight failure
        if not isinstance(failure, Exception):
            raise failure  # the primary interruption identity is preserved
        raise cleanup_fault


def bootstrap_private_listener(host: object, port: object, backlog: object) -> socket.socket:
    """Bind the exact configured loopback address, listen and hand off.

    Returns the successfully listening socket; its trusted caller owns
    acceptance and closure from the handoff on.  A port of zero hands
    off a socket whose operating-system-assigned port the caller
    observes through ``getsockname()``.  On any partial-setup outcome
    the owner performs exactly one cleanup and then releases the fixed
    typed failure or the interruption, preserving the primary
    interruption identity.
    """
    _admit_setup(host, port, backlog)
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    except OSError:
        raise ListenerBootstrapError(
            "private listener socket construction failed"
        ) from None
    try:
        try:
            sock.bind((host, port))
        except OSError:
            raise ListenerBootstrapError("private listener bind failed") from None
        try:
            sock.listen(backlog)
        except OSError:
            raise ListenerBootstrapError("private listener listen failed") from None
    except BaseException as failure:
        _rollback_once(sock, failure)
        raise
    return sock


def _admit_accept_listener(listener: object) -> None:
    """Re-admit the caller-owned loopback listening socket.

    Confirms the listener shape, the exact loopback local address and
    the listening state before any wait is opened; a foreign or
    incomplete listener keeps the fixed accept refusal with no wait
    and no timeout mutation.
    """
    if not isinstance(listener, socket.socket):
        raise PrivatePeerAcceptError("the accept listener is not an owned socket")
    if listener.family is not socket.AF_INET or listener.type is not socket.SOCK_STREAM:
        raise PrivatePeerAcceptError("the accept listener is not a loopback stream socket")
    if listener.fileno() < 0:
        raise PrivatePeerAcceptError("the accept listener is already closed")
    try:
        local = listener.getsockname()
    except OSError:
        raise PrivatePeerAcceptError("the accept listener has no local address") from None
    if local[:1] != (EXACT_LOOPBACK_HOST,):
        raise PrivatePeerAcceptError(
            "the accept listener is not bound to the exact loopback address"
        )
    try:
        accepting = listener.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)
    except OSError:
        raise PrivatePeerAcceptError("the accept listener has no listening state") from None
    if not accepting:
        raise PrivatePeerAcceptError("the accept listener is not listening")


def _admit_accept_end(end: object) -> None:
    """Re-admit the trusted finite absolute monotonic accept end."""
    if type(end) is not float or not math.isfinite(end):
        raise PrivatePeerAcceptError("the accept end is not an exact finite monotonic float")
    if end <= time.monotonic():
        raise PrivatePeerAcceptError("the accept end has already been spent")


def _restore_listener_timeout_once(
    listener: socket.socket, original_timeout: float | None, failure: BaseException | None
) -> bool:
    """Exactly one restoration of the temporarily changed timeout.

    Returns True when the timeout state is restored and False when the
    one restoration reports an ordinary fault, which is reported to
    the owner instead of replacing the in-flight fixed failure or
    interruption.  When the one restoration itself reports an
    interruption: a primary wait interruption - any non-Exception
    BaseException - keeps its original identity over the
    restoration's, a restoration interruption over an in-flight
    ordinary failure keeps its own identity, and with no in-flight
    failure the restoration interruption becomes the primary.
    """
    try:
        listener.settimeout(original_timeout)
    except BaseException as cleanup_fault:
        if isinstance(cleanup_fault, Exception):
            return False  # the ordinary restoration fault is reported to the owner
        if failure is not None and not isinstance(failure, Exception):
            raise failure  # the primary interruption identity is preserved
        raise cleanup_fault
    return True


def accept_private_peer(listener: object, end: object) -> PrivatePeerAcceptResult:
    """Accept one peer under the trusted accept end and hand it off once.

    The caller keeps ownership of the listener on every outcome, with
    no implicit bind or close at this boundary; the single
    nonblocking timeout mutation receives exactly one restoration
    attempt, armed before the timeout mutation itself; the bounded
    readiness wait is derived from the original end after setup, so
    the original end governs the wait without a second relative
    timeout mutation consuming the interval; a timed-out or not-ready
    wait returns the fixed typed timeout result with no peer; the
    original end is re-observed on the readiness return, so a crossed
    end keeps the fixed spent refusal with no accept call and a
    queued peer untouched; the prospective result is constructed
    inside the owned peer span and the original end is re-observed
    immediately before handoff; and a provisional peer stays locally
    owned until a successful handoff, is withheld and closed exactly
    once with the fixed refusal when the successful-state restoration
    fails or the original end crossed before handoff, and keeps the
    primary non-Exception interruption identity across the one owned
    cleanup.

    The freshly sampled positive remaining duration is admitted
    before the timeout mutation; an unrepresentable finite wait -
    one outside the platform time range - in the readiness wait stays
    inside the fixed setup refusal with no lower-level context; the
    original end is re-checked after setup, so a crossed end keeps
    the fixed spent refusal with no accept call and a queued peer
    untouched; a post-setup or readiness-return interruption keeps
    its identity with the one restoration attempt; and an accept that
    reports no ready peer - a timed-out wait or the nonblocking state
    - returns the fixed typed timeout result rather than a fixed
    refusal.
    """
    _admit_accept_listener(listener)
    _admit_accept_end(end)
    remaining = end - time.monotonic()
    if remaining <= 0:
        raise PrivatePeerAcceptError("the accept end has already been spent")
    original_timeout = listener.gettimeout()
    try:
        listener.settimeout(0.0)
    except (OSError, OverflowError, ValueError) as failure:
        _restore_listener_timeout_once(listener, original_timeout, failure)
        raise PrivatePeerAcceptError("the accept timeout could not be set") from None
    except BaseException as failure:
        _restore_listener_timeout_once(listener, original_timeout, failure)
        raise
    try:
        now = time.monotonic()
    except BaseException as failure:
        _restore_listener_timeout_once(listener, original_timeout, failure)
        raise
    if now >= end:
        _restore_listener_timeout_once(listener, original_timeout, None)
        raise PrivatePeerAcceptError("the accept end has already been spent")
    try:
        ready, _unreadable, _errors = select.select([listener], [], [], end - now)
    except (OSError, OverflowError, ValueError) as failure:
        _restore_listener_timeout_once(listener, original_timeout, failure)
        raise PrivatePeerAcceptError("the accept timeout could not be set") from None
    except BaseException as failure:
        _restore_listener_timeout_once(listener, original_timeout, failure)
        raise
    if not ready:
        _restore_listener_timeout_once(listener, original_timeout, None)
        return PrivatePeerAcceptResult(PEER_ACCEPT_TIMEOUT, None)
    try:
        crossed = time.monotonic() >= end
    except BaseException as failure:
        _restore_listener_timeout_once(listener, original_timeout, failure)
        raise
    if crossed:
        _restore_listener_timeout_once(listener, original_timeout, None)
        raise PrivatePeerAcceptError("the accept end has already been spent")
    try:
        peer, _peer_address = listener.accept()
    except BaseException as failure:
        _restore_listener_timeout_once(listener, original_timeout, failure)
        if isinstance(failure, (BlockingIOError, TimeoutError)):
            return PrivatePeerAcceptResult(PEER_ACCEPT_TIMEOUT, None)
        if isinstance(failure, OSError):
            raise PrivatePeerAcceptError("private peer accept failed") from None
        raise
    try:
        if not _restore_listener_timeout_once(listener, original_timeout, None):
            raise PrivatePeerAcceptError("the accept timeout could not be restored")
        result = PrivatePeerAcceptResult(PEER_ACCEPTED, peer)
        if time.monotonic() >= end:
            raise PrivatePeerAcceptError("the accept end crossed before handoff")
        return result
    except BaseException as failure:
        _rollback_once(peer, failure)
        raise
