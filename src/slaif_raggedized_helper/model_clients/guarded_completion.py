"""Private completion observation for a synchronous guarded gateway caller.

Create a scope with the trusted server request ID and enter ``scope.activate()``
around one guarded call on the same thread. The first guarded adapter entry
uses the opportunity, including an entry that refuses early. A nested scope
temporarily takes precedence. The caller can read ``scope.request_id`` and
``scope.observation`` after the block, including after a caller interruption.
Only the ID and the fixed unknown-completion outcome are retained.

An empty observation cannot prove non-dispatch or settle billing. A recorded
observation means completion and charging remain possible, independently of
whether the caller releases a response. It supplies no basis for automatic
replay. Response release, accounting and retry remain with their existing owners.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from threading import Lock, local

from ..schema import (
    Capability,
    CompletionOutcome,
    GeneratorPurpose,
    GeneratorRequest,
    GeneratorResult,
)

_active = local()


@dataclass(frozen=True, slots=True)
class _UnknownCompletion:
    request_id: str
    outcome: CompletionOutcome = field(default=CompletionOutcome.UNKNOWN_COMPLETION, init=False)


class _GuardedCompletionScope:
    __slots__ = ("_request_id", "_observation", "_entered", "_entry_lock")

    def __init__(self, request_id: str) -> None:
        # Match the private evidence caller's exact scalar and length rules.
        if type(request_id) is not str or not 1 <= len(request_id) <= 128:
            raise ValueError("completion scope requires a bounded server request ID")
        self._request_id = request_id
        self._observation: _UnknownCompletion | None = None
        self._entered = False
        self._entry_lock = Lock()

    @property
    def request_id(self) -> str:
        return self._request_id

    @property
    def observation(self) -> _UnknownCompletion | None:
        return self._observation

    @contextmanager
    def activate(self) -> Iterator[None]:
        with self._entry_lock:
            if self._entered:
                raise RuntimeError("completion scope has already been used")
            self._entered = True

        previous = getattr(_active, "scope", None)
        try:
            _active.scope = self
            yield
        finally:
            _active.scope = previous

    def _observe(self, request: GeneratorRequest, result: GeneratorResult) -> None:
        if type(request) is not GeneratorRequest or type(result) is not GeneratorResult:
            return
        request_id = getattr(request, "request_id", None)
        result_id = getattr(result, "request_id", None)
        capabilities = getattr(request, "required_capabilities", None)
        if (type(request_id) is str and request_id == self._request_id
                and type(result_id) is str and result_id == request_id
                and getattr(request, "purpose", None) is GeneratorPurpose.ANSWER
                and type(capabilities) is frozenset
                and all(type(capability) is Capability for capability in capabilities)
                and Capability.STREAMING not in capabilities
                and getattr(result, "outcome", None) is CompletionOutcome.UNKNOWN_COMPLETION):
            self._observation = _UnknownCompletion(self._request_id)


def _take_guarded_completion_scope() -> _GuardedCompletionScope | None:
    scope = getattr(_active, "scope", None)
    if scope is not None:
        # A reentrant or later call cannot adopt this scope.
        _active.scope = None
    return scope
