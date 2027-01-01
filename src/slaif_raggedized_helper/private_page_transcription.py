"""Read one approved full page through the configured, guarded Gateway.

The supervisor approves the original revision, renderer-verified PNG, model,
projector, route and rendered-input counting role. It owns fresh inference-only
authorization for the exact binding and current rights, independent of any
reader grant or inventory. Callbacks must cooperate with the supplied cutoff.
A returned observation requires human review. Failure after possible dispatch
can incur usage; this helper does not replay, persist, release or index results.
A matching connection observation checks the peer before Gateway dispatch.
Standalone calls need no peer observation.
"""

from collections.abc import Callable
from dataclasses import dataclass, replace
from math import isfinite
import re
from time import monotonic
from typing import TYPE_CHECKING

from .config import DegradationPolicy, GeneratorConfig, RouteCapabilities, RouteConfig
from .model_clients.gateway import (
    RESPONSES_PATH,
    GatewayGenerator,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    gateway_backend_fingerprint,
)
from .model_clients.transport import (
    GatewayTransport,
    resolve_endpoint_url,
    validate_destination_url,
)
from .private_dispatch_peer import _peer_allows_dispatch
from .private_online_page_image import OriginalPageImageBinding, PrivatePageImageResolver
from .private_page_transcription_output import PageTranscription, parse_page_transcription
from .private_page_transcription_request import (
    _LAYOUT_FORMAT,
    _LITERAL_FORMAT,
    build_page_transcription_request,
)
from .schema import CompletionOutcome, GeneratorResult, ModelIdentity, UsageMetrics, fingerprint

if TYPE_CHECKING:
    from .private_layout_choices import LayoutChoice
    from .private_page_layout import PageLayout

_FAILURE = "private page observation refused"
_QUOTE_FAILURE = "private visual quote refused"
_CHOICE_FAILURE = "private visual layout choice refused"
_SHA256 = re.compile(r"sha256:[0-9a-f]{64}")


@dataclass(frozen=True, slots=True, repr=False)
class PageObservation:
    binding: OriginalPageImageBinding
    request_id: str
    transcription: "PageTranscription | PageLayout"
    backend_fingerprint: str
    model: ModelIdentity
    projector_fingerprint: str
    prompt_fingerprint: str
    usage: UsageMetrics | None


@dataclass(frozen=True, slots=True, repr=False)
class PageQuote:
    """One provisional model-selected line for review against the original page."""

    binding: OriginalPageImageBinding
    request_id: str
    quote: str | None
    backend_fingerprint: str
    model: ModelIdentity
    projector_fingerprint: str
    prompt_fingerprint: str
    usage: UsageMetrics | None


@dataclass(frozen=True, slots=True, repr=False)
class PageChoice:
    """One provisional index into the approved choices for a page."""

    binding: OriginalPageImageBinding
    request_id: str
    choice: int | None
    backend_fingerprint: str
    model: ModelIdentity
    projector_fingerprint: str
    prompt_fingerprint: str
    usage: UsageMetrics | None


def _checked_config(config: GeneratorConfig) -> GeneratorConfig:
    if type(config) is not GeneratorConfig or type(config.route) is not RouteConfig:
        raise ValueError
    route = config.route
    if (
        type(route.capabilities) is not RouteCapabilities
        or type(config.degradation) is not DegradationPolicy
    ):
        raise ValueError
    caps = RouteCapabilities.model_validate(vars(route.capabilities), strict=True)
    route = RouteConfig.model_validate(vars(route) | {"capabilities": caps}, strict=True)
    degradation = DegradationPolicy.model_validate(vars(config.degradation), strict=True)
    checked = GeneratorConfig.model_validate(
        vars(config) | {"route": route, "degradation": degradation}, strict=True,
    )
    if (
        checked.max_retries != 0
        or checked.fallback is not None
        or degradation.enabled
        or degradation.allow
        or not caps.vision
        or not caps.json_mode
    ):
        raise ValueError
    return checked


def _transport_matches(transport: GatewayTransport, endpoint: str) -> bool:
    return (
        type(transport) is GatewayTransport
        and type(transport.endpoint_contract) is str
        and transport.endpoint_contract == "v1-responses"
        and type(transport.base_url) is str
        and not {"_resolve", "post_json"}.intersection(vars(transport))
        and type(transport.timeout_seconds) is float
        and isfinite(transport.timeout_seconds)
        and transport.timeout_seconds > 0
        and all(type(cap) is int and cap > 0 for cap in (
            transport.max_response_bytes, transport.max_sse_event_bytes, transport.max_stream_bytes,
        ))
        and resolve_endpoint_url(validate_destination_url(transport.base_url), RESPONSES_PATH)
        == endpoint
    )


def observe_page(
    binding: OriginalPageImageBinding,
    png: bytes,
    *,
    request_id: str,
    model: ModelIdentity,
    projector_fingerprint: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
    authorize: Callable[[OriginalPageImageBinding, float], bool],
    end: float,
    record_result: Callable[[str, CompletionOutcome, UsageMetrics | None, float], bool]
    | None = None,
    observation_format: str = _LITERAL_FORMAT,
) -> PageObservation:
    """Return one provisional terminal observation under fresh authority.

    The optional trusted callback receives the attributed one-attempt result's
    request ID, outcome, copied nullable usage and clipped absolute cutoff.
    It runs before parsing or final authorization and must return exact True
    within the cutoff. The receipt alone grants no permission to use the page.
    """
    return _guarded_page(
        binding, png, request_id=request_id, model=model,
        projector_fingerprint=projector_fingerprint, config=config, transport=transport,
        budget=budget, authorize=authorize, end=end, record_result=record_result,
        observation_format=observation_format,
    )


def quote_page(
    binding: OriginalPageImageBinding,
    png: bytes,
    *,
    question: str,
    request_id: str,
    model: ModelIdentity,
    projector_fingerprint: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
    authorize: Callable[[OriginalPageImageBinding, float], bool],
    end: float,
    record_result: Callable[[str, CompletionOutcome, UsageMetrics | None, float], bool]
    | None = None,
) -> PageQuote:
    """Request one provisional verbatim line from an approved original page.

    The supervisor separately owns the right to send the exact question. Its
    cooperative callback must confirm that right and current inference authority
    for the exact page, question and producer under each supplied cutoff.
    Human review, binding to reviewed source lines, citation and release belong
    to the outer operation. A null quote records that the model found no line.

    The optional trusted callback receives the attributed one-attempt result's
    request ID, outcome, copied nullable usage and clipped absolute cutoff.
    It runs before parsing or final authorization and must return exact True
    within the cutoff. The later serving disposition accounts for the
    completed answer operation separately.
    """
    return _guarded_page(
        binding, png, request_id=request_id, model=model,
        projector_fingerprint=projector_fingerprint, config=config, transport=transport,
        budget=budget, authorize=authorize, end=end, record_result=record_result,
        quote=True, question=question,
    )


def choose_page(
    binding: OriginalPageImageBinding,
    png: bytes,
    *,
    choices: "tuple[LayoutChoice, ...]",
    question: str,
    request_id: str,
    model: ModelIdentity,
    projector_fingerprint: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
    authorize: Callable[[OriginalPageImageBinding, float], bool],
    end: float,
    record_result: Callable[[str, CompletionOutcome, UsageMetrics | None, float], bool]
    | None = None,
) -> PageChoice:
    """Select one provisional choice for independent review of page and question.

    The caller binds the exact choices and question to its fresh inference
    approval. An index identifies one supplied choice. Relevance, citation and
    release require separate review. Result accounting precedes parsing.
    """
    return _guarded_page(
        binding, png, request_id=request_id, model=model,
        projector_fingerprint=projector_fingerprint, config=config, transport=transport,
        budget=budget, authorize=authorize, end=end, record_result=record_result,
        select_choice=True, choices=choices, question=question,
    )


def _guarded_page(
    binding: OriginalPageImageBinding,
    png: bytes,
    *,
    request_id: str,
    model: ModelIdentity,
    projector_fingerprint: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
    authorize: Callable[[OriginalPageImageBinding, float], bool],
    end: float,
    record_result: Callable[[str, CompletionOutcome, UsageMetrics | None, float], bool]
    | None = None,
    quote: bool = False,
    question: str | None = None,
    observation_format: str = _LITERAL_FORMAT,
    select_choice: bool = False,
    choices: "tuple[LayoutChoice, ...] | None" = None,
) -> PageObservation | PageQuote | PageChoice:
    try:
        if (
            type(end) is not float or not isfinite(end) or not 0 < end - monotonic() <= 30
            or type(binding) is not OriginalPageImageBinding
            or (select_choice and (
                quote or observation_format != _LITERAL_FORMAT
                or type(choices) is not tuple or not 1 <= len(choices) <= 64
            ))
            or (not select_choice and choices is not None)
            or type(projector_fingerprint) is not str
            or not _SHA256.fullmatch(projector_fingerprint)
            or not callable(authorize)
            or (record_result is not None and not callable(record_result))
            or type(budget) is not GatewayRenderedBudgetRoute
            or type(budget.observe) is not GatewayRenderedBudgetObserverWithEnd
            or not callable(budget.observe.callback)
            or type(budget.context_capacity) is not int
            or type(budget.template_build_id) is not str
            or type(budget.tokenizer_policy) is not str
        ):
            raise ValueError
        config = _checked_config(config)
        route = config.route
        endpoint = resolve_endpoint_url(route.base_url, RESPONSES_PATH)
        if not _transport_matches(transport, endpoint):
            raise ValueError
        observer = replace(budget.observe)
        budget = replace(budget, observe=observer)
        if not (
            config.output_reserve_tokens < budget.context_capacity <= config.context_expected_tokens
        ):
            raise ValueError

        approved_binding = replace(binding)
        now = monotonic()
        duration = min(end - now, config.deadline_seconds)
        cutoff = min(end, now + duration)
        choice_fields = ()
        if select_choice:
            from .private_layout_choices import LayoutChoice
            from .private_layout_selection import (
                build_layout_choice_request,
                parse_layout_selection,
            )

            if any(type(candidate) is not LayoutChoice for candidate in choices):
                raise ValueError
            choice_fields = tuple(
                (candidate, candidate.kind, candidate.positions, candidate.lines)
                for candidate in choices
            )
            request = build_layout_choice_request(
                approved_binding, choices=choices, question=question, request_id=request_id,
                model=model, max_output_tokens=config.output_reserve_tokens,
                deadline_seconds=duration,
            )
            count = len(choice_fields)
            result_type = PageChoice
        elif quote:
            from .private_visual_quote import build_visual_quote_request, parse_visual_quote

            request = build_visual_quote_request(
                approved_binding, question=question, request_id=request_id, model=model,
                max_output_tokens=config.output_reserve_tokens, deadline_seconds=duration,
            )
            parse_output = parse_visual_quote
            result_type = PageQuote
        else:
            result_type = PageObservation
            request = build_page_transcription_request(
                approved_binding, request_id=request_id, model=model,
                max_output_tokens=config.output_reserve_tokens, deadline_seconds=duration,
                observation_format=observation_format,
            )
            if observation_format == _LAYOUT_FORMAT:
                from .private_page_layout import PageLayout, parse_page_layout

                parse_output, output_type = parse_page_layout, PageLayout
            else:
                parse_output, output_type = parse_page_transcription, PageTranscription
        if (
            request.model.name != route.model
            or request.model.adapter not in (None, "gateway-responses")
        ):
            raise ValueError
        # A frozen request can still contain mutable item and image lists.
        approved_request = request.model_copy(deep=True)
        prompt = fingerprint(approved_request.items[0].text)
        if not monotonic() < cutoff:
            raise ValueError

        def choices_match() -> bool:
            return all(
                candidate.kind is kind and candidate.positions is positions
                and candidate.lines is lines
                for candidate, kind, positions, lines in choice_fields
            )

        def recheck(current: OriginalPageImageBinding, deadline: float) -> bool:
            return (
                current is approved_binding and binding == approved_binding
                and monotonic() < cutoff and choices_match()
                and authorize(binding, deadline) is True
                and binding == approved_binding and choices_match() and monotonic() < cutoff
            )

        dispatch_allowed = False

        def dispatch_check(deadline: float) -> bool:
            nonlocal dispatch_allowed
            if dispatch_allowed or type(deadline) is not float or deadline != cutoff:
                return False
            dispatch_allowed = (
                request == approved_request
                and recheck(approved_binding, deadline)
                and request == approved_request
                and _transport_matches(transport, endpoint)
                and _peer_allows_dispatch(request_id)
                and monotonic() < cutoff
            )
            return dispatch_allowed

        resolver = PrivatePageImageResolver(approved_binding, png, cutoff, recheck)
        generator = GatewayGenerator(
            config, transport=transport, image_resolver=resolver,
            clock=monotonic, rendered_budget=budget,
        )
        backend = gateway_backend_fingerprint(route)
        result = generator.generate_guarded(
            request, operation_end=cutoff, dispatch_check=dispatch_check,
        )
        if (
            not dispatch_allowed or request != approved_request or not monotonic() < cutoff
            or type(result) is not GeneratorResult
            or type(result.request_id) is not str or result.request_id != request_id
            or type(result.fingerprint) is not str or result.fingerprint != backend
            or type(result.outcome) is not CompletionOutcome
            or type(result.attempts) is not int or result.attempts != 1
        ):
            raise ValueError
        if record_result is not None:
            reported_usage = result.usage
            if reported_usage is not None:
                if type(reported_usage) is not UsageMetrics:
                    raise ValueError
                reported_usage = UsageMetrics.model_validate(vars(reported_usage), strict=True)
            if (
                not monotonic() < cutoff
                or record_result(request_id, result.outcome, reported_usage, cutoff) is not True
                or not monotonic() < cutoff
                or request != approved_request
            ):
                raise ValueError
        if result.outcome is not CompletionOutcome.TERMINAL or result.error is not None:
            raise ValueError
        if select_choice:
            if not choices_match():
                raise ValueError
            parsed = parse_layout_selection(result.text, count=count)
            if parsed is not None and (type(parsed) is not int or not 1 <= parsed <= count):
                raise ValueError
        else:
            parsed = parse_output(result.text)
            if not quote and type(parsed) is not output_type:
                raise ValueError
        usage = result.usage
        if usage is not None:
            if type(usage) is not UsageMetrics:
                raise ValueError
            usage = UsageMetrics.model_validate(vars(usage), strict=True)
        observation = result_type(
            approved_binding, request_id, parsed, backend, approved_request.model,
            projector_fingerprint, prompt, usage,
        )
        if recheck(approved_binding, end) and request == approved_request and monotonic() < cutoff:
            return observation
    except Exception:
        pass
    if select_choice:
        raise ValueError(_CHOICE_FAILURE) from None
    raise ValueError(_QUOTE_FAILURE if quote else _FAILURE) from None
