"""Prepare the private serving Gateway from already admitted startup facts.

The declared route and guarded count provider authorize construction. Only
independently witnessed, matching current evidence can supply readiness. The
caller owns the evidence's freshness and the already resolved transport value.
Preparation leaves transport creation and all dispatch to the existing adapter.
"""

from dataclasses import dataclass
import math
from time import monotonic

from . import private_online_serving_status as status
from .config import GeneratorConfig
from .model_clients.gateway import GatewayGenerator, GatewayRenderedBudgetRoute
from .probes import _header_value_unsafe_reason


@dataclass(frozen=True, repr=False)
class ServingGatewayEvidence:
    """The trusted current observation and its independently observed runtime."""

    observation: status.GatewayObservation
    runtime_scope: str


@dataclass(frozen=True, repr=False)
class ServingGatewayBudget:
    """An explicit guarded provider bound to the selected route and runtime."""

    route_identity: str
    runtime_scope: str
    route: GatewayRenderedBudgetRoute


@dataclass(frozen=True, repr=False)
class PreparedServingGateway:
    """The exact adapter and bounded observation under the original startup end."""

    generator: GatewayGenerator
    observation: status.GatewayObservation
    end: float


class ServingGatewayPreparationError(ValueError):
    """A fixed setup refusal before an adapter or observation is released."""

    def __init__(self) -> None:
        super().__init__("private serving Gateway preparation refused")


def _configured_route(config, selection, declared_route):
    if type(config) is not GeneratorConfig or type(declared_route) is not status.RouteEvidence:
        raise ServingGatewayPreparationError()
    status._validate_selection(selection)
    status._validate_route_evidence(declared_route)
    nominal = status.nominal_route_evidence(config.route)
    if (selection.route_identity != nominal.route_identity
            or declared_route.route_identity != nominal.route_identity
            or declared_route.api != nominal.api
            or declared_route.qualification is not None):
        raise ServingGatewayPreparationError()

    context = config.context_expected_tokens
    reserve = config.output_reserve_tokens
    deadline = config.deadline_seconds
    retries = config.max_retries
    if (type(context) is not int or type(reserve) is not int
            or not 0 < reserve < context
            or type(deadline) is not float or not math.isfinite(deadline) or deadline <= 0
            or type(retries) is not int or not 0 <= retries <= 5):
        raise ServingGatewayPreparationError()
    return nominal


def _matching_budget(provider, selection, context):
    if type(provider) is not ServingGatewayBudget:
        return None
    identity = getattr(provider, "route_identity", None)
    runtime = getattr(provider, "runtime_scope", None)
    route = getattr(provider, "route", None)
    if (type(identity) is not str or identity != selection.route_identity
            or type(runtime) is not str or runtime != selection.runtime_scope
            or type(route) is not GatewayRenderedBudgetRoute):
        return None
    capacity = getattr(route, "context_capacity", None)
    policy = getattr(route, "tokenizer_policy", None)
    build = getattr(route, "template_build_id", None)
    if (type(capacity) is not int or not 0 < capacity <= context
            or type(policy) is not str or not policy
            or type(build) is not str or not build
            or not callable(getattr(route, "observe", None))):
        return None
    return route


def _current_observation(current, selection, nominal):
    if type(current) is not ServingGatewayEvidence:
        return None
    try:
        runtime = current.runtime_scope
        observed = current.observation
        if (type(runtime) is not str or runtime != selection.runtime_scope
                or type(observed) is not status.GatewayObservation):
            return None
        status._validate_gateway(observed)
        if (not observed.ready or observed.route_identity != nominal.route_identity
                or observed.policy_epoch != selection.policy_epoch):
            return None
        evidence = observed.route_evidence
        if (evidence is None or evidence.route_identity != nominal.route_identity
                or evidence.api != nominal.api):
            return None
        record = evidence.qualification
        if (record is None or record.test_name != status.GATEWAY_QUALIFICATION_TEST_NAME
                or record.mode != status.RECORD_MODE_LIVE
                or record.status != status.RECORD_STATUS_PASS
                or record.code_scope != selection.code_scope
                or record.model_scope != selection.model_scope
                or record.runtime_scope != runtime
                or record.recorded_at.utcoffset() is None):
            return None
    except (AttributeError, TypeError, ValueError, OverflowError):
        return None
    return observed


def prepare_serving_gateway(config, selection, declared_route, *, end,
                            budget=None, current=None, api_key=None):
    """Prepare the selected Gateway without opening a transport or counting input.

    Missing or mismatched evidence or budget produces the established unready
    observation with nominal route evidence. That adapter has no guarded provider.
    A mismatched declaration, invalid setup or spent startup end refuses outright.
    The accepted observation and qualification are carried unchanged. Per-request
    deadlines and rendered counts remain the existing guarded adapter's work.
    """
    try:
        if type(end) is not float or not math.isfinite(end) or not 0 < end - monotonic():
            raise ServingGatewayPreparationError()
        nominal = _configured_route(config, selection, declared_route)
        if api_key is None:
            if config.api_key_ref is not None:
                raise ServingGatewayPreparationError()
        elif type(api_key) is not str or not api_key or _header_value_unsafe_reason(api_key):
            raise ServingGatewayPreparationError()
        provider = _matching_budget(budget, selection, config.context_expected_tokens)
        observed = (_current_observation(current, selection, nominal)
                    if provider is not None else None)
        if observed is None:
            provider = None
            observed = status.GatewayObservation(
                nominal.route_identity, selection.policy_epoch, False, nominal)
        generator = GatewayGenerator(config, api_key=api_key, rendered_budget=provider)
        result = PreparedServingGateway(generator, observed, end)
        if monotonic() >= end:
            raise ServingGatewayPreparationError()
        return result
    except (AttributeError, TypeError, ValueError, OverflowError):
        pass
    finally:
        # An interruption keeps its identity without retaining preparation values here.
        api_key = generator = result = None
    raise ServingGatewayPreparationError()
