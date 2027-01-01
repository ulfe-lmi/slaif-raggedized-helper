"""Private supervised scan operation over an admitted answer handoff.

The supervisor owns the reviewed roster, the independent image and citation
approvals, and the lifetime of the borrowed stores. Only a private citation
and available usage can leave the operation. No HTTP route is registered.
"""

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass, replace
from math import isfinite
from time import monotonic

from .model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from .private_layout_choices import LayoutChoice, encode_choices
from .private_online_serving_slots import (
    ServingOperationSlot,
    ServingSlotOutcome,
    _SLOT_LIMIT,
    admit_serving_operation,
)
from .private_online_page_read import read_original_page
from .private_policy_request import _call_deadline_ms
from .private_page_transcription_request import _LAYOUT_FORMAT, _LITERAL_FORMAT
from .private_scan_answer import ScanLineAnswer, ScanLineOutcome
from .private_scan_policy import observe_current_scan_line
from .private_scan_reopen import reopen_scan_citation
from .private_visual_lookup import ReviewedPage, VisualHit, _page_identity, _pin_reviewed_pages
from .schema import CompletionOutcome, UsageMetrics

_FAILURE = "private scan serving refused"


@dataclass(frozen=True, slots=True, repr=False)
class LayoutReview:
    """Independent approvals for selection and for the exact proposed answer."""

    approve_choices: Callable[[ReviewedPage, str, tuple[LayoutChoice, ...], float], bool]
    approve_answer: Callable[[ReviewedPage, str, LayoutChoice, float], bool]


def _pin_choices(choices):
    pins = tuple((choice.kind, choice.positions, choice.lines) for choice in choices)

    def unchanged():
        return all(
            type(choice) is LayoutChoice and choice.kind is kind
            and choice.positions is positions and choice.lines is lines
            for choice, (kind, positions, lines) in zip(choices, pins, strict=True)
        )

    return unchanged


@dataclass(frozen=True, slots=True, repr=False)
class LayoutCitation:
    """One reviewed choice and its ordered canonical literal support."""

    choice: LayoutChoice
    citations: tuple[bytes, ...]


@dataclass(frozen=True, slots=True, repr=False)
class ServedScan:
    status: str
    citation: bytes | LayoutCitation | None
    usage: UsageMetrics | None


def execute_scan_answer(
    handoff, *, reader, request_id, restrictions, end, pool, root, pages,
    authorize, allow_image, approve_citation, inventory, originals, model,
    projector_fingerprint, config, transport, budget, byte_ceiling, image_ceiling,
    record_result: Callable[[str, CompletionOutcome, UsageMetrics | None, float], bool]
    | None = None,
    layout_review: LayoutReview | None = None,
    approve_literal: Callable[[ReviewedPage, str, bytes, float], bool] | None = None,
) -> ServedScan | ServingSlotOutcome:
    """Hold one operation slot through scan observation and citation reopening.

    Each supervisor approval is bracketed by the original admission check.
    Citation staging additionally requires fresh source authorization. The
    original admission must still hold after slot release.
    """
    bound = admission = request = operation = record = envelope = None
    snapshot = slot = None
    try:
        from .private_scan_handoff import bind_scan_handoff

        bound = bind_scan_handoff(
            handoff, reader=reader, request_id=request_id, restrictions=restrictions, end=end,
        )
        if (
            type(end) is not float or not isfinite(end) or not 0 < end - monotonic() <= 30
            or type(pages) is not tuple or not 1 <= len(pages) <= 32
            or type(byte_ceiling) is not int or byte_ceiling < 1
            or type(image_ceiling) is not int or image_ceiling < 1
            or type(budget) is not GatewayRenderedBudgetRoute
            or type(budget.observe) is not GatewayRenderedBudgetObserverWithEnd
            or not callable(budget.observe.callback)
            or (approve_literal is not None and not callable(approve_literal))
            or (record_result is not None and not callable(record_result))
            or not all(map(callable, (authorize, allow_image, approve_citation)))
        ):
            raise ValueError

        if layout_review is not None and (
            type(layout_review) is not LayoutReview
            or not callable(layout_review.approve_choices)
            or not callable(layout_review.approve_answer)
        ):
            raise ValueError
        review_choices = None if layout_review is None else layout_review.approve_choices
        review_answer = None if layout_review is None else layout_review.approve_answer

        admission = bound.admission
        request, operation = admission.request, admission.operation
        record, envelope = operation.admission, handoff.envelope
        policy = record.policy
        question, effective = bound.question, bound.restrictions
        observer = budget.observe
        budget_callback = observer.callback
        page_identities = tuple(_page_identity(page) for page in pages)
        pages_match = _pin_reviewed_pages(pages)

        def fields():
            return (
                handoff.end, handoff.consumed_prefix_bytes, handoff.unconsumed_suffix,
                handoff.supplied_form, envelope, admission.route, request,
                operation.required_operations, record.principal_id, record.grants,
                record.operations, record.policy_id, record.authorization_status,
                record.selection, record._expected_selection_bytes, record._owner_pid,
                restrictions, effective, budget.context_capacity, budget.template_build_id,
                budget.tokenizer_policy,
            )

        snapshot = deepcopy(fields())

        def unchanged():
            return (
                handoff.route_admission is admission and handoff.envelope is envelope
                and admission.request is request and admission.operation is operation
                and operation.admission is record and record._reader is reader
                and record.policy is policy and record._invalid is False
                and bound.admission is admission and bound.restrictions is effective
                and bound.question == request.question == question
                and bound.request_id == admission.request_id == request_id
                and bound.end == admission.end == record._end == end
                and budget.observe is observer and observer.callback is budget_callback
                and fields() == snapshot
                and pages_match() is True
                and (layout_review is None or (
                    type(layout_review) is LayoutReview
                    and layout_review.approve_choices is review_choices
                    and layout_review.approve_answer is review_answer
                ))
            )

        def current(cutoff):
            return (
                type(cutoff) is float and isfinite(cutoff) and monotonic() < cutoff <= end
                and unchanged()
                and record.recheck(deadline_ms=_call_deadline_ms(cutoff)) is True
                and unchanged() and monotonic() < cutoff
            )

        def guarded(callback):
            def approve(value, cutoff):
                if not current(cutoff):
                    return False
                approved = callback(value, cutoff) is True
                return current(cutoff) and approved

            return approve

        approved_page = approved_choices = None

        def approve_choices(page, asked, choices, cutoff):
            nonlocal approved_page, approved_choices
            if (not current(cutoff) or type(asked) is not str or asked != question
                    or type(page) is not ReviewedPage
                    or page.work.observation_format != _LAYOUT_FORMAT):
                raise ValueError
            page_identity = _page_identity(page)
            owned_page, = (candidate for candidate, identity
                           in zip(pages, page_identities, strict=True)
                           if identity == page_identity and candidate == page)
            encode_choices(choices)
            if approved_choices is not None and (
                approved_page is not owned_page or choices != approved_choices
            ):
                raise ValueError
            copied_page = deepcopy(page)
            copied_choices = tuple(replace(choice) for choice in choices)
            page_matches = _pin_reviewed_pages((page, copied_page))
            choices_match = _pin_choices((*choices, *copied_choices))
            if not current(cutoff) or not page_matches() or not choices_match():
                raise ValueError
            allowed = review_choices(copied_page, question, copied_choices, cutoff) is True
            if not current(cutoff) or not page_matches() or not choices_match():
                raise ValueError
            if allowed:
                approved_page = owned_page
                approved_choices = tuple(replace(choice) for choice in choices)
            elif approved_choices is not None:
                raise ValueError
            return allowed

        def observe_budget(rendered_request, payload, attempt, cutoff):
            if not current(cutoff):
                raise ValueError
            observation = budget_callback(rendered_request, payload, attempt, cutoff)
            if not current(cutoff):
                raise ValueError
            return observation

        if not current(end):
            raise ValueError
        slot = admit_serving_operation(admission, pool)
        if type(slot) is ServingSlotOutcome and slot.kind == _SLOT_LIMIT and current(end):
            return slot
        if type(slot) is not ServingOperationSlot:
            raise ValueError

        primary = recheck_answer = None
        try:
            if not current(end):
                raise ValueError
            outcome = observe_current_scan_line(
                root, pages, question, reader=reader, supplied_bytes=handoff.supplied_form,
                restrictions=effective, authorize=guarded(authorize), inventory=inventory,
                allow_image=guarded(allow_image), request_id=request_id, model=model,
                projector_fingerprint=projector_fingerprint, config=config, transport=transport,
                budget=replace(
                    budget, observe=GatewayRenderedBudgetObserverWithEnd(observe_budget),
                ),
                end=end,
                **({"record_result": record_result} if record_result is not None else {}),
                **({"approve_choices": approve_choices} if layout_review is not None else {}),

            )
            if type(outcome) is not ScanLineOutcome or not current(end):
                raise ValueError
            citation = None
            status = outcome.status
            if status == "answered":
                from .private_scan_citation import ScanLayoutAnswer, _checked_projection

                answer = outcome.answer
                if type(answer) not in (ScanLineAnswer, ScanLayoutAnswer):
                    raise ValueError
                hit = answer.hit
                page, = (
                    page for page, identity in zip(pages, page_identities, strict=True)
                    if identity == (hit.scope, hit.manifest_id, hit.work_key)
                    and page.work.binding == answer.observation.binding
                    and page.work.binding.page_number == hit.page_number
                    and page.work.binding.image_ref.image_id == hit.image_id
                    and page.revision.revision_id == hit.revision_id
                )
                reopen_options = dict(
                    reader=reader, supplied_bytes=handoff.supplied_form, restrictions=effective,
                    authorize=guarded(approve_citation), inventory=inventory, originals=originals,
                    request_id=request_id, byte_ceiling=byte_ceiling, image_ceiling=image_ceiling,
                    end=end,
                )
                if type(answer) is ScanLayoutAnswer:
                    from .private_page_transcription import PageChoice
                    from .private_scan_response import _checked_layout_citations

                    if (layout_review is None or page is not approved_page
                            or page.work.observation_format != _LAYOUT_FORMAT
                            or type(hit) is not VisualHit
                            or type(answer.observation) is not PageChoice
                            or type(answer.choice) is not LayoutChoice
                            or approved_choices is None):
                        raise ValueError
                    observation = answer.observation
                    selected, choice = observation.choice, answer.choice
                    encode_choices((choice,))
                    scope, binding, blocks = _checked_projection(
                        hit, page, request_id, hit.blocks, byte_ceiling,
                    )
                    support = zip(choice.positions, choice.lines, strict=True)
                    if (
                        type(selected) is not int or not 1 <= selected <= len(approved_choices)
                        or choice != approved_choices[selected - 1]
                        or observation.request_id != request_id
                        or any(position > len(blocks) or blocks[position - 1].text != line
                               for position, line in support)
                    ):
                        raise ValueError
                    choice_matches = _pin_choices((choice,))
                    hit_snapshot = deepcopy(hit)
                    observation_snapshot = deepcopy(observation)

                    def answer_matches():
                        return (
                            answer.hit is hit and hit == hit_snapshot and outcome.answer is answer
                            and answer.observation is observation
                            and observation.choice is selected
                            and observation == observation_snapshot
                            and answer.choice is choice and choice_matches()
                        )

                    def approve_selected():

                        if not current(end) or not answer_matches():
                            raise ValueError
                        callback_page, callback_choice = deepcopy(page), replace(choice)
                        page_matches = _pin_reviewed_pages((callback_page,))
                        callback_choice_matches = _pin_choices((callback_choice,))
                        if not current(end) or not answer_matches():
                            raise ValueError
                        allowed = (review_answer(callback_page, question, callback_choice, end)
                                   is True)
                        if (not current(end) or not answer_matches() or not page_matches()
                                or not callback_choice_matches()):
                            raise ValueError
                        return allowed

                    if approve_selected():
                        from .private_scan_reopen import reopen_layout_citations

                        def approve_support(candidate, cutoff):
                            if not answer_matches():
                                raise ValueError
                            allowed = reopen_options["authorize"](candidate, cutoff)
                            if not answer_matches():
                                raise ValueError
                            return allowed

                        records = reopen_layout_citations(
                            root, answer, page, **(reopen_options | {"authorize": approve_support}),
                        )
                        citation = LayoutCitation(replace(choice), records)
                        _, checked = _checked_layout_citations(citation, request_id, byte_ceiling)
                        for item, pos in zip(checked, choice.positions, strict=True):
                            if (
                                item["document_id"] != scope.document_id
                                or item["document_revision"] != scope.revision_id
                                or item["product_version"] != scope.version
                                or item["page_number"] != binding.page_number
                                or item["image_path"] != f"/v1/images/{binding.image_ref.image_id}"
                                or item["source_span"]["block_id"] != blocks[pos - 1].block_id
                            ):
                                raise ValueError
                        recheck_answer = approve_selected
                    else:
                        status = "unsupported"
                else:
                    if page.work.observation_format != _LITERAL_FORMAT:
                        raise ValueError
                    if approve_literal is not None:
                        answer_snapshot = deepcopy(answer)
                        observation = answer.observation
                    citation = reopen_scan_citation(root, answer, page, **reopen_options)
                    if type(citation) is not bytes or not 0 < len(citation) <= byte_ceiling:
                        raise ValueError
                    if approve_literal is not None:
                        from .private_scan_response import _checked_citation

                        support = citation
                        checked = _checked_citation(support, request_id)
                        scope = hit.scope
                        image_id = page.work.binding.image_ref.image_id
                        if (
                            checked["document_id"] != scope.document_id
                            or checked["document_revision"] != scope.revision_id
                            or checked["product_version"] != scope.version
                            or checked["page_number"] != page.work.binding.page_number
                            or checked["image_path"] != f"/v1/images/{image_id}"
                            or checked["excerpt"] != answer.block.text
                            or checked["source_span"]["block_id"] != answer.block.block_id
                            or checked["source_span"]["anchor"] != answer.block.anchor
                        ):
                            raise ValueError
                        image_record = inventory.lookup(image_id)
                        image_snapshot = deepcopy(image_record)

                        def literal_current():
                            return (
                                current(end) and outcome.answer is answer
                                and outcome.status == "answered"
                                and answer.hit is hit and answer.observation is observation
                                and answer == answer_snapshot
                                and inventory.lookup(image_id) is image_record
                                and image_record == image_snapshot
                            )

                        def verify_original():
                            return read_original_page(
                                image_id, handoff.supplied_form, reader,
                                restrictions=effective, end=end, originals=originals,
                                record=image_record, max_bytes=image_ceiling,
                            ) is not None

                        def approve_selected_literal():
                            if not literal_current():
                                raise ValueError
                            candidate = deepcopy(page)
                            page_matches = _pin_reviewed_pages((candidate,))
                            if not verify_original() or not literal_current():
                                raise ValueError
                            allowed = approve_literal(candidate, question, support, end) is True
                            if (
                                not literal_current() or not verify_original()
                                or not literal_current() or not page_matches()
                            ):
                                raise ValueError
                            return allowed

                        if approve_selected_literal():
                            recheck_answer = approve_selected_literal
                        else:
                            status, citation = "unsupported", None
            elif outcome.answer is not None:
                raise ValueError
            result = ServedScan(status, citation, outcome.usage)
        except BaseException as exc:
            primary = exc

        try:
            slot.release()
        except BaseException as exc:
            if primary is None or (
                isinstance(primary, Exception) and not isinstance(exc, Exception)
            ):
                primary = exc
        if primary is not None:
            raise primary
        if current(end) and (recheck_answer is None or recheck_answer()):
            return result
    except Exception:
        pass
    finally:
        handoff = bound = admission = request = operation = record = envelope = None
        snapshot = slot = reopen_options = None
    raise ValueError(_FAILURE) from None
