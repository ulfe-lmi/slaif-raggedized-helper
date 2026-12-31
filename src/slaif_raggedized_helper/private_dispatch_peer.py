"""Request-local observation for synchronous answer dispatch.

A zero-wait poll guards the next attempt against known local peer failure.
Write half-close remains admissible. An already transmitted POST keeps its
existing completion accounting and has no active interruption guarantee.
"""

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
import select
from socket import socket


_FAILURE = select.POLLERR | select.POLLHUP | select.POLLNVAL


@dataclass(slots=True)
class _Observation:
    request_id: str | None
    peer: socket | None


_current: ContextVar[_Observation | None] = ContextVar("dispatch_peer", default=None)


@contextmanager
def _observe_peer(request_id: str, peer: socket | None):
    observation = _Observation(request_id, peer)
    peer = None
    token = _current.set(observation)
    try:
        yield
    finally:
        # Copied contexts share the observation, so resetting the token
        # alone would leave them with a live reference to the peer.
        observation.peer = None
        observation.request_id = None
        _current.reset(token)


def _peer_allows_dispatch(request_id: str) -> bool:
    observation = _current.get()
    if observation is None or observation.request_id != request_id:
        return True
    peer = observation.peer
    if peer is None:
        return True
    try:
        fd = peer.fileno()
        if fd < 0:
            return False
        poller = select.poll()
        poller.register(fd, 0)
        return not any(events & _FAILURE for _, events in poller.poll(0))
    except (OSError, ValueError):
        return False
    finally:
        peer = None
