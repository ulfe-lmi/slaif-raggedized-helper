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
from .private_layout_choices import LayoutChoice
from .private_online_serving_slots import (
    ServingOperationSlot,
    ServingSlotOutcome,
    _SLOT_LIMIT,
    admit_serving_operation,
)
from .private_policy_request import _call_deadline_ms
from .private_scan_answer import ScanLineAnswer, ScanLineOutcome
from .private_scan_policy import observe_current_scan_line
from .private_scan_reopen import reopen_scan_citation
from .private_visual_lookup import _page_identity, _pin_reviewed_pages
from .schema import CompletionOutcome, UsageMetrics

_FAILURE = "private scan serving refused"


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
            or (record_result is not None and not callable(record_result))
            or not all(map(callable, (authorize, allow_image, approve_citation)))
        ):
            raise ValueError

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

        primary = None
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
            )
            if type(outcome) is not ScanLineOutcome or not current(end):
                raise ValueError
            citation = None
            if outcome.status == "answered":
                answer = outcome.answer
                if type(answer) is not ScanLineAnswer:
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
                citation = reopen_scan_citation(
                    root, answer, page, reader=reader, supplied_bytes=handoff.supplied_form,
                    restrictions=effective, authorize=guarded(approve_citation),
                    inventory=inventory, originals=originals, request_id=request_id,
                    byte_ceiling=byte_ceiling, image_ceiling=image_ceiling, end=end,
                )
                if type(citation) is not bytes or not 0 < len(citation) <= byte_ceiling:
                    raise ValueError
            elif outcome.answer is not None:
                raise ValueError
            result = ServedScan(outcome.status, citation, outcome.usage)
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
        if current(end):
            return result
    except Exception:
        pass
    finally:
        handoff = bound = admission = request = operation = record = envelope = None
        snapshot = slot = None
    raise ValueError(_FAILURE) from None
