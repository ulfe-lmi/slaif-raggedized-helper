"""Private answer selection from one reviewed scan page.

The supervisor owns the current reader scope, reviewed page and purpose,
original and PNG approval, model/route/projector and inference permission.
The two trusted callbacks cooperate with a shared cutoff. An answer is a
reviewed visual line with its existing page provenance and observed usage.
It grants no authority to release anything. Private outcomes distinguish why
an answer was withheld and preserve available usage from a completed quote.
Keep these outcomes inside the trusted operation.
"""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass, replace
from math import isfinite
from time import monotonic
from typing import Literal, TYPE_CHECKING

from .config import GeneratorConfig
from .model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    gateway_backend_fingerprint,
)
from .model_clients.transport import GatewayTransport
from .private_online_page_image import OriginalPageImageBinding, _matches_page_png
from .private_online_page_inventory import PageInventory
from .private_online_page_read import OriginalPageReadRecord
from .private_page_layout import PageLayout, encode_page_layout
from .private_page_transcription_request import _LAYOUT_FORMAT, _REQUIRED
from .private_page_visual_blocks import _check_revision, read_reviewed_page_projection
from .private_visual_lookup import (
    ReviewedPage,
    VisualHit,
    _page_identity,
    _pin_reviewed_pages,
    search_reviewed_pages,
)
from .provenance_records import Block, Grants, Restrictions, reader_allows
from .raw_lexical_search import _authority
from .schema import CompletionOutcome, ModelIdentity, UsageMetrics
from .source_evidence import _json

if TYPE_CHECKING:
    from .private_layout_choices import LayoutChoice
    from .private_page_transcription import PageQuote
    from .private_scan_citation import ScanLayoutAnswer

_FAILURE = "private scan line answer refused"


@dataclass(frozen=True, slots=True, repr=False)
class ScanLineAnswer:
    hit: VisualHit
    block: Block
    observation: PageQuote


@dataclass(frozen=True, slots=True, repr=False)
class ScanLineOutcome:
    """Private disposition and available usage for one completed operation."""

    status: Literal["no_hit", "tied", "unsupported", "unmatched", "duplicate", "answered"]
    answer: ScanLineAnswer | ScanLayoutAnswer | None
    usage: UsageMetrics | None


def _check_hits(hits: tuple[VisualHit, ...]) -> None:
    if type(hits) is not tuple or len(hits) > 2:
        raise ValueError
    for hit in hits:
        if (
            type(hit) is not VisualHit or type(hit.score) is not float
            or not isfinite(hit.score) or hit.score <= 0
        ):
            raise ValueError
    if len(hits) == 2 and hits[0].score < hits[1].score:
        raise ValueError


def _approved_image(
    inventory: PageInventory, page: ReviewedPage, hit: VisualHit,
) -> OriginalPageReadRecord:
    record = inventory.lookup(hit.image_id)
    binding = page.work.binding
    if (
        type(record) is not OriginalPageReadRecord
        or type(record.binding) is not OriginalPageImageBinding or record.binding != binding
        or record.revision != page.revision
        or record.document_id != hit.scope.document_id
        or record.scope_bytes != _json(hit.scope.model_dump(mode="json"))
        or type(record.png) is not bytes
        or not _matches_page_png(record.png, binding)
    ):
        raise ValueError
    return record


def answer_scan_line(
    root: str,
    pages: tuple[ReviewedPage, ...],
    question: str,
    *,
    grants: Grants | None,
    restrictions: Restrictions | None = None,
    authorize: Callable[[tuple[ReviewedPage, ...], float], bool],
    inventory: PageInventory,
    allow_image: Callable[[ReviewedPage, float], bool],
    request_id: str,
    model: ModelIdentity,
    projector_fingerprint: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
    end: float,
) -> ScanLineAnswer | None:
    """Return only the exact reviewed answer from the private scan operation."""
    return observe_scan_line(
        root, pages, question, grants=grants, restrictions=restrictions,
        authorize=authorize, inventory=inventory, allow_image=allow_image,
        request_id=request_id, model=model, projector_fingerprint=projector_fingerprint,
        config=config, transport=transport, budget=budget, end=end,
    ).answer


def observe_scan_line(
    root: str,
    pages: tuple[ReviewedPage, ...],
    question: str,
    *,
    grants: Grants | None,
    restrictions: Restrictions | None = None,
    authorize: Callable[[tuple[ReviewedPage, ...], float], bool],
    inventory: PageInventory,
    allow_image: Callable[[ReviewedPage, float], bool],
    request_id: str,
    model: ModelIdentity,
    projector_fingerprint: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
    end: float,
    record_result: Callable[[str, CompletionOutcome, UsageMetrics | None, float], bool]
    | None = None,
    approve_choices: Callable[[ReviewedPage, str, tuple[LayoutChoice, ...], float], bool]
    | None = None,
) -> ScanLineOutcome:
    """Observe a scoped lookup and at most one guarded quote or layout selection.

    The aggregate callback checks the same eligible pages and current scope.
    The independent image callback approves the selected page and exact
    question, original bytes, image, model, projector, route and answer use.
    Layout choices additionally require independent approval before image use
    and during selection. A selection remains provisional.
    A miss or top-score tie stops before image use. After a completed quote,
    an absent, unmatched or ambiguous line withholds the answer and retains
    only the disposition and available usage. Ordinary refusal raises the
    same fixed error, and interruptions propagate. Outcomes convey no release
    authority and must stay inside the trusted operation.
    """
    try:
        if (
            type(end) is not float or not isfinite(end) or not 0 < end - monotonic() <= 30
            or type(pages) is not tuple or not 1 <= len(pages) <= 32
            or type(inventory) is not PageInventory
            or not callable(authorize) or not callable(allow_image)
            or (record_result is not None and not callable(record_result))
            or (approve_choices is not None and not callable(approve_choices))
        ):
            raise ValueError
        authority = _authority(grants, restrictions)
        identities = tuple(_page_identity(page) for page in pages)
        eligible_indices = tuple(
            index for index, (scope, _, _) in enumerate(identities)
            if reader_allows(scope, *authority)
        )
        original_current = _pin_reviewed_pages(pages)
        eligible = deepcopy(tuple(pages[index] for index in eligible_indices))
        callback_pages = deepcopy(eligible)
        eligible_identities = tuple(identities[index] for index in eligible_indices)
        if tuple(_page_identity(page) for page in callback_pages) != eligible_identities:
            raise ValueError
        callback_current = _pin_reviewed_pages(callback_pages) if callback_pages else None

        def stable_pages() -> bool:
            return (
                monotonic() < end and _authority(grants, restrictions) == authority
                and original_current()
                and callback_pages == eligible
                and (callback_current is None or callback_current())
                and monotonic() < end
            )

        if not stable_pages():
            raise ValueError
        valid_inputs = (
            type(model) is ModelIdentity
            and type(config) is GeneratorConfig
            and type(transport) is GatewayTransport
            and type(budget) is GatewayRenderedBudgetRoute
            and type(budget.observe) is GatewayRenderedBudgetObserverWithEnd
        )
        image_index = inventory._pages
        if valid_inputs:
            model_snapshot = deepcopy(model)
            config_snapshot = deepcopy(config)
            transport_snapshot = vars(transport).copy()
            budget_identity = (
                budget.context_capacity, budget.tokenizer_policy, budget.template_build_id,
            )
            observer = budget.observe
            observer_callback = observer.callback

        def stable_inputs() -> bool:
            return (
                valid_inputs and model == model_snapshot and config == config_snapshot
                and vars(transport) == transport_snapshot
                and (
                    budget.context_capacity, budget.tokenizer_policy, budget.template_build_id,
                ) == budget_identity
                and budget.observe is observer and observer.callback is observer_callback
                and inventory._pages is image_index
            )

        def authorize_layout_lookup(candidates, cutoff):
            if cutoff != end or not stable_pages():
                return False
            allowed = authorize(candidates, cutoff) is True
            return stable_pages() and allowed

        layout_lookup = any(page.work.observation_format == _LAYOUT_FORMAT for page in eligible)
        hits = search_reviewed_pages(
            root, pages, question, grants=grants, restrictions=restrictions,
            authorize=authorize_layout_lookup if layout_lookup else authorize, end=end, k=2,
        )
        if not stable_pages():
            raise ValueError
        _check_hits(hits)
        if not hits:
            return ScanLineOutcome("no_hit", None, None)
        if len(hits) == 2 and hits[0].score == hits[1].score:
            return ScanLineOutcome("tied", None, None)

        if not stable_inputs():
            raise ValueError

        hit = deepcopy(hits[0])
        matches = [
            index for index, (page, identity) in enumerate(zip(
                eligible, eligible_identities, strict=True,
            ))
            if identity == (hit.scope, hit.manifest_id, hit.work_key)
            and page.revision.revision_id == hit.revision_id
            and page.work.binding.page_number == hit.page_number
            and page.work.binding.image_ref.image_id == hit.image_id
        ]
        index, = matches
        page = eligible[index]
        binding = page.work.binding
        _check_revision(page.revision, page.work)

        image_record = image_snapshot = None

        def stable(cutoff: float) -> bool:
            return (
                type(cutoff) is float and monotonic() < cutoff <= end
                and stable_pages() and hits[0] == hit and stable_inputs()
                and image_record == image_snapshot
                and monotonic() < cutoff
            )

        def approved(cutoff: float) -> bool:
            return (
                stable(cutoff) and authorize(callback_pages, cutoff) is True
                and stable(cutoff) and allow_image(callback_pages[index], cutoff) is True
                and stable(cutoff)
            )

        if page.work.observation_format == _LAYOUT_FORMAT:
            from .private_layout_choices import layout_choices
            from .private_page_transcription import PageChoice, choose_page
            from .private_scan_citation import ScanLayoutAnswer

            def layout_current(cutoff: float) -> bool:
                if not stable(cutoff):
                    return False
                allowed = authorize(callback_pages, cutoff) is True
                if not stable(cutoff) or not allowed:
                    return False
                allowed = allow_image(callback_pages[index], cutoff) is True
                return stable(cutoff) and allowed

            capabilities = config_snapshot.route.capabilities
            if (
                approve_choices is None or not _REQUIRED <= model_snapshot.declared_capabilities
                or not capabilities.vision or not capabilities.json_mode
            ):
                return ScanLineOutcome("unsupported", None, None)

            dependency, blocks, layout = read_reviewed_page_projection(
                root, page.manifest_id, page.work, revision=page.revision,
                authorize=lambda work, cutoff: (
                    work is page.work and cutoff == end and layout_current(cutoff)
                ),
                end=end,
            )
            if (
                type(layout) is not PageLayout or dependency.extraction_id != hit.extraction_id
                or blocks != hit.blocks or not stable(end)
            ):
                raise ValueError
            # Admit the retained record independently of whether it has usable choices.
            encode_page_layout(layout)
            try:
                choices = layout_choices(layout)
            except ValueError:
                if not layout_current(end):
                    raise ValueError
                return ScanLineOutcome("unsupported", None, None)

            review_choices = deepcopy(choices)
            pinned_fields = tuple(
                (choice.kind, choice.positions, choice.lines) for choice in review_choices
            )

            def choices_current(cutoff: float) -> bool:
                return (
                    layout_current(cutoff)
                    and all(
                        candidate.kind is kind and candidate.positions is positions
                        and candidate.lines is lines
                        for candidate, (kind, positions, lines) in zip(
                            review_choices, pinned_fields, strict=True,
                        )
                    )
                )

            def approve_layout(cutoff: float) -> bool:
                if not choices_current(cutoff):
                    raise ValueError
                allowed = approve_choices(callback_pages[index], question, review_choices, cutoff)
                if not choices_current(cutoff):
                    raise ValueError
                return allowed is True

            if not approve_layout(end):
                return ScanLineOutcome("unsupported", None, None)

            image_record = _approved_image(inventory, page, hit)
            image_snapshot = deepcopy(image_record)
            if not choices_current(end):
                raise ValueError

            def authorize_choice(candidate, cutoff):
                return candidate == binding and approve_layout(cutoff)

            def observe_budget(request, payload, render_attempt, cutoff):
                if not choices_current(cutoff):
                    raise ValueError
                result = observer_callback(request, payload, render_attempt, cutoff)
                if not choices_current(cutoff):
                    raise ValueError
                return result

            layout_budget = replace(
                budget, observe=GatewayRenderedBudgetObserverWithEnd(observe_budget),
            )
            accounted = None

            def account_choice(candidate_id, outcome, usage, cutoff):
                nonlocal accounted
                if (
                    accounted is not None or type(candidate_id) is not str
                    or candidate_id != request_id or type(outcome) is not CompletionOutcome
                    or (usage is not None and type(usage) is not UsageMetrics)
                    or type(cutoff) is not float or not monotonic() < cutoff <= end
                ):
                    return False
                # A completed dispatch is accounted even if authority has since changed.
                accounted = outcome, deepcopy(usage)
                recorded = (
                    record_result is None
                    or record_result(candidate_id, outcome, deepcopy(usage), cutoff) is True
                )
                return choices_current(cutoff) and recorded

            observation = choose_page(
                binding, image_snapshot.png, choices=choices, question=question,
                request_id=request_id, model=model, projector_fingerprint=projector_fingerprint,
                config=config, transport=transport, budget=layout_budget,
                authorize=authorize_choice, end=end, record_result=account_choice,
            )
            if (
                not stable(end) or type(observation) is not PageChoice
                or type(observation.binding) is not OriginalPageImageBinding
                or replace(observation.binding) != binding
                or type(observation.request_id) is not str or observation.request_id != request_id
                or accounted != (CompletionOutcome.TERMINAL, observation.usage)
                or observation.model != model_snapshot
                or observation.projector_fingerprint != projector_fingerprint
                or observation.backend_fingerprint != gateway_backend_fingerprint(
                    config_snapshot.route,
                )
            ):
                raise ValueError
            observation = deepcopy(observation)
            selected = observation.choice
            if not approve_layout(end):
                raise ValueError
            if selected is None:
                return ScanLineOutcome("unsupported", None, observation.usage)
            if type(selected) is not int or not 1 <= selected <= len(choices):
                raise ValueError
            return ScanLineOutcome(
                "answered", ScanLayoutAnswer(hit, choices[selected - 1], observation),
                observation.usage,
            )

        if not approved(end):
            raise ValueError
        image_record = _approved_image(inventory, page, hit)
        image_snapshot = deepcopy(image_record)
        if not stable(end):
            raise ValueError

        from .private_page_transcription import PageQuote, quote_page

        def authorize_quote(candidate, cutoff):
            return candidate == binding and approved(cutoff)

        observation = quote_page(
            binding, image_snapshot.png, question=question, request_id=request_id, model=model,
            projector_fingerprint=projector_fingerprint, config=config, transport=transport,
            budget=budget, authorize=authorize_quote, end=end,
            **({"record_result": record_result} if record_result is not None else {}),
        )
        if (
            not stable(end) or type(observation) is not PageQuote
            or observation.binding != binding or observation.request_id != request_id
            or observation.model != model_snapshot
            or observation.projector_fingerprint != projector_fingerprint
            or observation.backend_fingerprint != gateway_backend_fingerprint(config_snapshot.route)
            or (observation.quote is not None and type(observation.quote) is not str)
        ):
            raise ValueError
        observation = deepcopy(observation)
        usage = observation.usage
        if observation.quote is None:
            outcome = ScanLineOutcome("unsupported", None, usage)
        else:
            blocks = [block for block in hit.blocks if block.text == observation.quote]
            if not blocks:
                outcome = ScanLineOutcome("unmatched", None, usage)
            elif len(blocks) > 1:
                outcome = ScanLineOutcome("duplicate", None, usage)
            else:
                block = blocks[0]
                if (
                    type(block) is not Block or block.kind != "visual"
                    or block.origin != "visual_transcription"
                    or block.revision_id != hit.revision_id
                    or block.extraction_id != hit.extraction_id
                    or block.page_ref != f"page:{hit.page_number}"
                ):
                    raise ValueError
                answer = ScanLineAnswer(hit, block, observation)
                outcome = ScanLineOutcome("answered", answer, usage)
        if approved(end):
            return outcome
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
