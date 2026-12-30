"""Bounded selected-model route for the contextualize annotation generator.

Prepares the annotation generator for the bounded contextualize command
over exactly one explicit operator-chosen mode: the configured gateway
route or the private direct native adapter.  Preparation admits the
selection, builds the actual adapter (the configured gateway generator
or the direct native generator, with the existing trusted
``RenderedBudgetRoute`` when the explicitly budgeted direct route
supplies one) on the real transport wrapped in the actual existing
:class:`BudgetedTransport`, and records the nominal selected identity,
reflecting in the prepared identity's capabilities the selected
configuration's JSON declaration only - the configured gateway route's
JSON-mode capability, or the selected direct configuration's tested
JSON grammar declaration - with the name, adapter, any revision and
the lower adapter's original admission validation preserved exactly.
Construction spends no allowance and calls no transport: the prepared
client makes zero HTTP calls until its normal ``generate`` entry is
invoked, and only that entry performs the actual adapter call, with the
same original absolute monotonic end, the same ``BudgetedTransport``
allowance and no fallback.  An attempt is reserved at the boundary
before every actual call, including native template application and any
permitted connect retry.  The distinct boundary categories - attempted
template/model-related transport, pre-dispatch failure, known response
and ambiguous dispatch - are exposed as a separate safe content-free
snapshot; the actual model execution count stays unavailable because
neither adapter can observe it at the transport boundary, and denied or
ambiguous work is counted in its own category, never filled in as
executions.  The nominal annotation purpose and the selected model
identity (the required name, plus any explicitly supplied adapter or
revision against the actual selected identity) are guarded before
transport, including the direct case.  Every refusal of
the selection (unsupported or unconfigured mode, elapsed caller
deadline, malformed budget) occurs before any transport activity.
Trusted callers can explicitly prepare a guarded Gateway selection with
a rendered-budget route and a dispatch check. The existing Gateway
adapter owns rendered admission, end clipping and the check before each
permitted dispatch.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from typing import Callable

from .config import RaggedizedConfig
from .model_clients.direct import DirectNativeGenerator, RenderedBudgetRoute
from .model_clients.gateway import GatewayGenerator, GatewayRenderedBudgetRoute
from .model_clients.transport import GatewayTransport
from .probes import BudgetedTransport, _direct_materialization_gap, resolve_secret_reference
from .schema import (
    Capability,
    GeneratorPurpose,
    GeneratorRequest,
    GeneratorResult,
    ModelIdentity,
)

_MODES = ("gateway", "direct")
_ADAPTER_TOKENS = ("gateway-responses", "native-completion")


class ModelRouteError(ValueError):
    """Fixed content-free refusal of the selected annotation model route.

    The closed code set is mode, config, deadline, budget and request.  The
    message carries only the fixed code: no source, route path, raw
    supplied bytes or response content, and every refusal occurs before
    any transport activity.
    """

    def __init__(self, code):
        super().__init__("model route refused: " + code)
        self.code = code


@dataclass(frozen=True)
class RouteBoundaryEvidence:
    """Safe content-free transport-boundary accounting for one route run.

    The counts are the real ``BudgetedTransport`` categories: attempted
    template-related and model-related transport work, positively
    pre-dispatch failures, known responses and ambiguous dispatches, plus
    the remaining call allowance.  No source, route path, raw supplied
    byte or response content is retained; denied or ambiguous work stays
    in its own category, is never filled in as model executions, and the
    actual model execution count remains unavailable at the transport
    boundary.
    """

    attempted_template_work: int
    attempted_model_calls: int
    pre_dispatch_failures: int
    known_responses: int
    ambiguous_dispatches: int
    remaining_dispatches: int


class SelectedAnnotationClient:
    """A prepared zero-HTTP selected annotation generator client.

    Construction admits the selection and builds the actual adapter on
    the real transport wrapped in the real ``BudgetedTransport`` with the
    caller's absolute end and strict finite allowance; it spends no
    allowance and calls no transport.  The nominal selected identity
    (the configured model with the fixed selected adapter token) is
    guarded before any transport, including the direct case, and its
    JSON_MODE capability reflects only the selected configuration's JSON
    declaration (the configured gateway route's JSON-mode capability, or
    the selected direct configuration's tested JSON grammar
    declaration); the name, adapter and any revision are preserved
    exactly and no model capability is copied from the input plan or the
    other route.  ``generate``
    is the only entry that performs the actual adapter call: it guards
    the nominal annotation purpose and the selected model of the request
    before any transport activity, and the existing admission, duration,
    output and retry contracts of the selected adapter are preserved
    unchanged. An explicitly guarded Gateway selection uses the adapter's
    guarded entry with the selected absolute end and supplied check.
    ``boundary_evidence`` is a separate safe content-free snapshot of the
    real transport-boundary counts at any point.
    """

    def __init__(
        self,
        mode,
        config,
        *,
        end,
        max_dispatches,
        rendered_budget: RenderedBudgetRoute | None = None,
        clock: Callable[[], float] = time.monotonic,
        _gateway_guard: tuple[GatewayRenderedBudgetRoute, Callable[[float], bool]] | None = None,
    ):
        _admit(mode, config, end, max_dispatches, rendered_budget, clock)
        gateway_budget = None
        self._dispatch_check: Callable[[float], bool] | None = None
        if _gateway_guard is not None:
            if mode != "gateway":
                raise ModelRouteError("mode")
            gateway_budget, self._dispatch_check = _gateway_guard
            if (
                type(gateway_budget) is not GatewayRenderedBudgetRoute
                or not callable(self._dispatch_check)
            ):
                raise ModelRouteError("config")
        if mode == "gateway":
            generator = config.generator
            api_key = None
            if generator.api_key_ref is not None:
                resolution = resolve_secret_reference(config.secrets[generator.api_key_ref])
                if resolution.status != "resolved":
                    raise ModelRouteError("config")
                api_key = resolution.value
            route = generator.route
            inner = GatewayTransport(
                route.base_url, timeout_seconds=route.timeout_seconds, api_key=api_key
            )
        else:
            direct = config.direct_generation
            inner = GatewayTransport(
                direct.destination.base_url,
                timeout_seconds=direct.deadline_seconds,
                endpoint_contract="native",
            )
        self._budgeted = BudgetedTransport(
            inner, deadline=end, max_dispatches=max_dispatches, clock=clock
        )
        if mode == "gateway":
            self._adapter = GatewayGenerator(
                generator,
                api_key=api_key,
                transport=self._budgeted,
                clock=clock,
                rendered_budget=gateway_budget,
            )
        else:
            self._adapter = DirectNativeGenerator(
                direct, transport=self._budgeted, clock=clock, rendered_budget=rendered_budget
            )
        identity = self._adapter.identity
        if (
            identity is None
            or type(identity) is not ModelIdentity
            or not identity.name
            or identity.adapter not in _ADAPTER_TOKENS
        ):
            raise ModelRouteError("config")
        # The prepared identity's JSON_MODE capability reflects only the
        # selected configuration's JSON declaration: the configured
        # gateway route's JSON-mode capability, or the selected direct
        # configuration's tested JSON grammar declaration.  The name,
        # adapter and any revision are preserved exactly, and the lower
        # adapter's original admission validation is unchanged.
        if mode == "gateway":
            json_declared = config.generator.route.capabilities.json_mode
        else:
            json_declared = config.direct_generation.capabilities.json_grammar_tested
        if json_declared:
            identity = identity.model_copy(
                update={
                    "declared_capabilities": identity.declared_capabilities
                    | frozenset({Capability.JSON_MODE})
                }
            )
        self.identity = identity
        self._deadline = end

    @property
    def deadline(self) -> float:
        """The original absolute monotonic end held by the client."""
        return self._deadline

    def generate(self, request: GeneratorRequest) -> GeneratorResult:
        """The only actual entry: one bounded generation on the selected route.

        The nominal annotation purpose and the selected model are guarded
        before any transport activity: the required name always matches,
        and any explicitly supplied adapter or revision must match the
        actual selected identity.  Optional identity fields absent from the
        supplied model are preserved at this adapter boundary (the lower
        worker keeps its stronger exact requirements).
        """
        if (
            type(request) is not GeneratorRequest
            or request.purpose is not GeneratorPurpose.ANNOTATION
            or request.model.name != self.identity.name
            or (
                request.model.adapter is not None and request.model.adapter != self.identity.adapter
            )
            or (
                request.model.revision is not None
                and request.model.revision != self.identity.revision
            )
        ):
            raise ModelRouteError("request")
        if self._dispatch_check is not None:
            return self._adapter.generate_guarded(
                request, operation_end=self._deadline, dispatch_check=self._dispatch_check
            )
        return self._adapter.generate(request)

    def boundary_evidence(self) -> RouteBoundaryEvidence:
        """The separate safe content-free transport-boundary snapshot."""
        b = self._budgeted
        return RouteBoundaryEvidence(
            attempted_template_work=b.kind_counts["template_work"],
            attempted_model_calls=b.kind_counts["model_dispatch"],
            pre_dispatch_failures=b.pre_dispatch_failures,
            known_responses=b.responses_received,
            ambiguous_dispatches=b.ambiguous_dispatches,
            remaining_dispatches=b.remaining_dispatches,
        )


def _admit(mode, config, end, max_dispatches, rendered_budget, clock):
    """Admit the selection inputs before any transport activity."""
    if type(mode) is not str or mode not in _MODES:
        raise ModelRouteError("mode")
    if type(config) is not RaggedizedConfig:
        raise ModelRouteError("config")
    if type(end) is not float or not math.isfinite(end):
        raise ModelRouteError("deadline")
    if not clock() < end:
        raise ModelRouteError("deadline")
    if type(max_dispatches) is not int or isinstance(max_dispatches, bool) or max_dispatches <= 0:
        raise ModelRouteError("budget")
    if rendered_budget is not None and mode == "gateway":
        raise ModelRouteError("mode")
    if rendered_budget is not None and type(rendered_budget) is not RenderedBudgetRoute:
        raise ModelRouteError("config")
    if mode == "gateway":
        generator = config.generator
        if generator.route is None:
            raise ModelRouteError("config")
        if generator.fallback is not None:
            raise ModelRouteError("config")
    else:
        if _direct_materialization_gap(config.direct_generation) is not None:
            raise ModelRouteError("config")


def prepare_annotation_route(
    mode,
    config,
    *,
    end,
    max_dispatches,
    rendered_budget: RenderedBudgetRoute | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> SelectedAnnotationClient:
    """Prepare (without calling) the ordinary selected annotation generator.

    ``mode`` is the one explicit operator-chosen mode, ``config`` the
    admitted actual config, ``end`` the caller's absolute monotonic
    deadline and ``max_dispatches`` the strict explicit finite transport
    call allowance.  The returned prepared client makes zero HTTP calls
    and spends no allowance until its normal ``generate`` entry is
    invoked; the selected route is never fallback-eligible.
    """
    return SelectedAnnotationClient(
        mode,
        config,
        end=end,
        max_dispatches=max_dispatches,
        rendered_budget=rendered_budget,
        clock=clock,
    )


def prepare_guarded_gateway_annotation_route(
    config: RaggedizedConfig,
    *,
    end: float,
    max_dispatches: int,
    rendered_budget: GatewayRenderedBudgetRoute,
    dispatch_check: Callable[[float], bool],
    clock: Callable[[], float] = time.monotonic,
) -> SelectedAnnotationClient:
    """Prepare a guarded Gateway annotation client for a trusted caller.

    Preparation makes zero HTTP calls. The Gateway adapter admits a fresh
    rendered observation and calls ``dispatch_check`` with the clipped
    absolute end before each dispatch, including retries. Dispatch requires
    literal ``True`` and a still-live end. The caller supplies the check and
    the real rendered-budget route. Actual attempts use the original
    selected client's finite allowance and boundary accounting.
    """
    return SelectedAnnotationClient(
        "gateway",
        config,
        end=end,
        max_dispatches=max_dispatches,
        clock=clock,
        _gateway_guard=(rendered_budget, dispatch_check),
    )
