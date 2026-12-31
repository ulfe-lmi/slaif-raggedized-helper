"""Bind a trusted in-memory scan approval to an already prepared plan Gateway.

The startup caller owns the current selection, plan pin, role roots and
prepared resources. The approval covers the exact reviewed pages and an
independently qualified image-counting implementation. Binding verifies
their declared associations without opening stores, testing deployed
counting parity or granting request authority. Per-request authorization,
store custody and manifest reopen remain with the operation owners.
"""

from collections.abc import Callable
from dataclasses import dataclass
from math import isfinite
from time import monotonic
from types import MappingProxyType

from . import private_online_serving_status as status
from .config import ServingStoreRootsConfig
from .model_clients.gateway import (
    RESPONSES_PATH,
    GatewayGenerator,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from .model_clients.transport import resolve_endpoint_url
from .private_online_page_inventory import PageInventory
from .private_online_page_read import OriginalPageReadRecord
from .private_online_serving_gateway import (
    PreparedServingGateway,
    ServingGatewayBudget,
    ServingGatewayEvidence,
    _current_observation,
    _matching_budget,
)
from .private_online_serving_pages import ServingPages
from .private_online_serving_plan import _MAX_TOTAL_BUDGET, _valid_pin
from .private_online_serving_stores import PageStoreCustody
from .private_page_transcription import _checked_config, _transport_matches
from .private_page_visual_blocks import _check_revision
from .private_scan_profile import ScanProfile, _pin_layout_review
from .private_scan_serving import LayoutReview
from .private_visual_lookup import ReviewedPage, _page_identity
from .schema import Capability, CompletionOutcome, ModelIdentity, UsageMetrics
from .source_evidence import _json

_FAILURE = "private scan plan binding refused"


@dataclass(frozen=True, slots=True, repr=False, kw_only=True)
class ScanPlanApproval:
    """Reviewed roster and image budget supplied by the trusted startup caller."""

    plan_sha256: str
    pages: tuple[ReviewedPage, ...]
    inventory: PageInventory
    authorize: Callable[[tuple[ReviewedPage, ...], str, float], bool]
    allow_image: Callable[[ReviewedPage, str, float], bool]
    approve_citation: Callable[[ReviewedPage, str, float], bool]
    model: ModelIdentity
    projector_fingerprint: str
    image_budget: ServingGatewayBudget
    record_usage: Callable[[str, str, UsageMetrics | None, float], bool]
    record_result: (
        Callable[[str, CompletionOutcome, UsageMetrics | None, float], bool] | None
    ) = None
    layout_review: LayoutReview | None = None
    approve_literal: Callable[[ReviewedPage, str, bytes, float], bool] | None = None


def _check_roster(approval, page_records, nominal, model_name):
    inventory = approval.inventory
    model = approval.model
    if (
        type(page_records) is not ServingPages
        or type(page_records.custody) is not PageStoreCustody
        or not page_records.custody._initialized()
        or type(inventory) is not PageInventory
        or page_records.inventory is not inventory
        or type(inventory._pages) is not MappingProxyType
        or type(approval.pages) is not tuple or not 1 <= len(approval.pages) <= 32
        or type(model) is not ModelIdentity or model.name != model_name
        or type(model.declared_capabilities) is not frozenset
        or not {Capability.VISION, Capability.JSON_MODE} <= model.declared_capabilities
        or type(approval.projector_fingerprint) is not str
        or not all(map(callable, (
            approval.authorize, approval.allow_image, approval.approve_citation,
            approval.record_usage,
        )))
    ):
        raise ValueError

    image_ids = set()
    coordinates = set()
    for page in approval.pages:
        scope, _, _ = _page_identity(page)
        work = page.work
        _check_revision(page.revision, work)
        image_id = work.binding.image_ref.image_id
        coordinate = (scope.revision_id, work.binding.page_number)
        record = inventory.lookup(image_id)
        if (
            image_id in image_ids
            or coordinate in coordinates
            or work.model != model
            or work.projector_fingerprint != approval.projector_fingerprint
            or work.backend_fingerprint != nominal.route_identity
            or type(record) is not OriginalPageReadRecord
            or record.binding != work.binding or record.revision != page.revision
            or record.document_id != scope.document_id
            or record.scope_bytes != _json(scope.model_dump(mode="json"))
        ):
            raise ValueError
        image_ids.add(image_id)
        coordinates.add(coordinate)


def bind_scan_profile(
    approval, *, plan_sha256, prepared_gateway, selection, page_records,
    store_roots, output_reserve, deadline_seconds, end,
) -> ScanProfile:
    """Prepare a scan profile offline under the original operation-free startup end.

    The plan supplies its approved output reserve and deadline separately.
    The existing Gateway adapter supplies the transport after the other
    checks pass. The derived role names the reviewed observation store.
    This adapter acquires no original lease and forwards no startup inputs.
    """
    try:
        if (
            type(approval) is not ScanPlanApproval
            or not _valid_pin(plan_sha256) or not _valid_pin(approval.plan_sha256)
            or approval.plan_sha256 != plan_sha256
            or type(end) is not float or not isfinite(end) or not monotonic() < end
            or type(prepared_gateway) is not PreparedServingGateway
            or type(prepared_gateway.end) is not float or prepared_gateway.end != end
            or type(store_roots) is not ServingStoreRootsConfig
            or type(deadline_seconds) is not float or not 0 < deadline_seconds <= 30
        ):
            raise ValueError

        layout_review = approval.layout_review
        review_matches = _pin_layout_review(layout_review)
        record_result = approval.record_result
        approve_literal = approval.approve_literal
        if approve_literal is not None and not callable(approve_literal):
            raise ValueError
        if record_result is not None and not callable(record_result):
            raise ValueError

        root = ServingStoreRootsConfig._check_path(store_roots.derived)
        generator = prepared_gateway.generator
        if type(generator) is not GatewayGenerator or generator._transport is not None:
            raise ValueError
        config = _checked_config(generator._config)
        nominal = status.nominal_route_evidence(config.route)
        status._validate_selection(selection)
        current = ServingGatewayEvidence(prepared_gateway.observation, selection.runtime_scope)
        if (
            selection.route_identity != nominal.route_identity
            or selection.fallback_name is not None
            or _current_observation(current, selection, nominal) is None
        ):
            raise ValueError

        text = generator._rendered_budget
        if (
            type(text) is not GatewayRenderedBudgetRoute
            or type(text.context_capacity) is not int
            or not 0 < text.context_capacity <= config.context_expected_tokens
            or not callable(text.observe)
        ):
            raise ValueError
        status._scope(text.tokenizer_policy, _FAILURE, 256)
        status._scope(text.template_build_id, _FAILURE, 256)
        image = _matching_budget(
            approval.image_budget, selection, min(text.context_capacity, _MAX_TOTAL_BUDGET),
        )
        if (
            image is None or image is text or image.observe is text.observe
            or type(image.observe) is not GatewayRenderedBudgetObserverWithEnd
            or not callable(image.observe.callback)
            or type(output_reserve) is not int
            or not 0 < output_reserve <= config.output_reserve_tokens
            or output_reserve >= image.context_capacity
        ):
            raise ValueError
        status._scope(image.tokenizer_policy, _FAILURE, 256)
        status._scope(image.template_build_id, _FAILURE, 256)
        _check_roster(approval, page_records, nominal, config.route.model)
        config = config.model_copy(update={
            "output_reserve_tokens": output_reserve,
            "deadline_seconds": min(deadline_seconds, config.deadline_seconds),
        })
        if (
            approval.record_result is not record_result
            or approval.approve_literal is not approve_literal
            or not review_matches(approval.layout_review) or not monotonic() < end
        ):
            raise ValueError
        transport = generator._transport_instance()
        endpoint = resolve_endpoint_url(config.route.base_url, RESPONSES_PATH)
        if not _transport_matches(transport, endpoint):
            raise ValueError
        result = ScanProfile(
            root=root, pages=approval.pages, inventory=approval.inventory,
            authorize=approval.authorize, allow_image=approval.allow_image,
            approve_citation=approval.approve_citation, model=approval.model,
            projector_fingerprint=approval.projector_fingerprint, config=config,
            transport=transport, budget=image, record_usage=approval.record_usage,
            record_result=record_result, layout_review=layout_review,
            **({} if approve_literal is None else {"approve_literal": approve_literal}),
        )
        if (
            approval.record_result is record_result
            and approval.approve_literal is approve_literal
            and getattr(result, "approve_literal", None) is approve_literal
            and review_matches(approval.layout_review) and monotonic() < end
        ):
            return result
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
