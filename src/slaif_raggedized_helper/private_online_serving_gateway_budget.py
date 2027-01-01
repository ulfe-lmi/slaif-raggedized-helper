"""Bind an approved text counter to the private Gateway budget provider."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import math
from time import monotonic

from . import private_online_serving_status as status
from .config import GeneratorConfig
from .model_clients.gateway import (
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from .private_online_serving_gateway import ServingGatewayBudget
from .schema import MAX_INPUT_CHARS, MAX_INPUT_ITEMS, GeneratorPurpose, GeneratorRequest, TextItem

__all__ = ["GatewayTextCountDeclaration", "GatewayTextCounterWithEnd", "ServingGatewayBudgetError",
           "prepare_serving_gateway_budget"]

_MAX_PAYLOAD_BYTES = 1_048_576
_MAX_PROMPT_TOKENS = 2_147_483_647
_MAX_IDENTITY_CHARS = 256
_REFUSED = "private serving Gateway budget refused"


@dataclass(frozen=True, slots=True, repr=False)
class GatewayTextCounterWithEnd:
    """An explicit counter over exact wire bytes and the guarded dispatch end.

    The callback receives the payload and an absolute monotonic end in seconds.
    A synchronous counter must itself bound its active work by that end. The
    adapter checks the deadline before dispatch, after the callback returns.
    """

    callback: Callable[[bytes, float], int | None]

    def __post_init__(self) -> None:
        if not callable(self.callback):
            raise ValueError("counter callback must be callable")

    def __call__(self, payload: bytes, dispatch_end: float) -> int | None:
        return self.callback(payload, dispatch_end)


@dataclass(frozen=True, slots=True, repr=False)
class GatewayTextCountDeclaration:
    """Independent approved identities and a pure bounded counter over wire bytes."""

    route_identity: str
    runtime_scope: str
    tokenizer_policy: str
    template_build_id: str
    context_capacity: int
    payload_cap_bytes: int
    count_bytes: Callable[[bytes], int | None] | GatewayTextCounterWithEnd


class ServingGatewayBudgetError(ValueError):
    """Fixed refusal at the private budget setup boundary."""

    def __init__(self) -> None:
        super().__init__(_REFUSED)


def _text_request(request: object) -> bool:
    if type(request) is not GeneratorRequest:
        return False
    request_id = getattr(request, "request_id", None)
    purpose = getattr(request, "purpose", None)
    images = getattr(request, "images", ())
    items = getattr(request, "items", None)
    return (
        type(request_id) is str and 0 < len(request_id) <= 128
        and type(purpose) is GeneratorPurpose and purpose is not GeneratorPurpose.VISUAL
        and (images is None or (type(images) is list and not images))
        and type(items) is list and 0 < len(items) <= MAX_INPUT_ITEMS
        and all(type(item) is TextItem and type(getattr(item, "text", None)) is str
                and 0 < len(item.text) <= MAX_INPUT_CHARS for item in items)
    )


def prepare_serving_gateway_budget(
    config: GeneratorConfig,
    expected_runtime_scope: str,
    declaration: GatewayTextCountDeclaration,
    *,
    end: float,
) -> ServingGatewayBudget:
    """Build the existing budget form without counting or opening resources.

    The already approved deterministic counter measures input under its named
    policy over the guarded adapter's exact final bytes. A
    ``GatewayTextCounterWithEnd`` receives the live dispatch end from the
    adapter for every permitted attempt. The adapter owns the separately
    requested output reserve, total decision and dispatch deadline.
    """
    try:
        if (type(end) is not float or not math.isfinite(end) or not end > monotonic()
                or type(config) is not GeneratorConfig
                or type(declaration) is not GatewayTextCountDeclaration):
            raise ServingGatewayBudgetError()
        nominal = status.nominal_route_evidence(config.route)
        status._scope(expected_runtime_scope, _REFUSED, _MAX_IDENTITY_CHARS)
        status._scope(declaration.runtime_scope, _REFUSED, _MAX_IDENTITY_CHARS)
        status._scope(declaration.tokenizer_policy, _REFUSED, _MAX_IDENTITY_CHARS)
        status._scope(declaration.template_build_id, _REFUSED, _MAX_IDENTITY_CHARS)
        capacity = declaration.context_capacity
        payload_cap = declaration.payload_cap_bytes
        context = config.context_expected_tokens
        if (type(declaration.route_identity) is not str
                or declaration.route_identity != nominal.route_identity
                or declaration.runtime_scope != expected_runtime_scope
                or type(context) is not int or type(capacity) is not int
                or not 0 < capacity <= context
                or type(payload_cap) is not int or not 0 < payload_cap <= _MAX_PAYLOAD_BYTES
                or not callable(declaration.count_bytes)):
            raise ServingGatewayBudgetError()
        # The closure retains only the admitted declaration, separately from setup.
        route = _observation_route(declaration)
        budget = ServingGatewayBudget(nominal.route_identity, expected_runtime_scope, route)
        if not end > monotonic():
            raise ServingGatewayBudgetError()
        return budget
    except (AttributeError, OSError, TypeError, ValueError, OverflowError):
        pass
    finally:
        config = declaration = route = budget = None
    raise ServingGatewayBudgetError()


def _observation_route(declaration: GatewayTextCountDeclaration) -> GatewayRenderedBudgetRoute:
    counter = declaration.count_bytes

    def observe(
        request: GeneratorRequest, payload: bytes, render_attempt: str,
        dispatch_end: float | None = None,
    ) -> GatewayRenderedBudgetObservation | None:
        if (type(payload) is not bytes or not 0 < len(payload) <= declaration.payload_cap_bytes
                or type(render_attempt) is not str
                or not 0 < len(render_attempt) <= _MAX_IDENTITY_CHARS
                or not _text_request(request)):
            return None
        if type(counter) is GatewayTextCounterWithEnd:
            if (type(dispatch_end) is not float or not math.isfinite(dispatch_end)
                    or dispatch_end <= 0 or dispatch_end <= monotonic()):
                return None
            count = counter(payload, dispatch_end)
        else:
            count = counter(payload)
        if type(count) is not int or not 0 <= count <= _MAX_PROMPT_TOKENS:
            return None
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload,
            prompt_tokens=count,
            request_id=request.request_id,
            backend_fingerprint=declaration.route_identity,
            template_build_id=declaration.template_build_id,
            tokenizer_policy=declaration.tokenizer_policy,
            context_capacity=declaration.context_capacity,
            render_attempt=render_attempt,
        )

    return GatewayRenderedBudgetRoute(
        context_capacity=declaration.context_capacity,
        tokenizer_policy=declaration.tokenizer_policy,
        template_build_id=declaration.template_build_id,
        observe=(GatewayRenderedBudgetObserverWithEnd(observe)
                 if type(counter) is GatewayTextCounterWithEnd else observe),
    )
