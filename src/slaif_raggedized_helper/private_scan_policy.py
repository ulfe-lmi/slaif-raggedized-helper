"""Private current-policy entry for a supervised single-line scan answer."""

from __future__ import annotations

from collections.abc import Callable
from math import isfinite
from time import monotonic
from typing import TYPE_CHECKING

from .config import GeneratorConfig
from .model_clients.gateway import GatewayRenderedBudgetRoute
from .model_clients.transport import GatewayTransport
from .private_online_operation_admission import (
    OnlineOperationAdmission,
    _admit_online_operation_fixed_end,
)
from .private_online_page_inventory import PageInventory
from .private_policy_capture import PolicyCaptureReader
from .private_policy_request import _MAX_DEADLINE_MS, PolicyRequestAdmission
from .private_scan_answer import ScanLineAnswer, ScanLineOutcome, observe_scan_line
from .private_visual_lookup import ReviewedPage, _page_identity
from .provenance_records import Grants, Restrictions
from .schema import CompletionOutcome, ModelIdentity, UsageMetrics, fingerprint
from .supplied_policy_eligibility import _find_rule

if TYPE_CHECKING:
    from .private_layout_choices import LayoutChoice

_OPERATIONS = ("answer", "sources:read")
_FAILURE = "private current scan answer refused"


def answer_current_scan_line(
    root: str,
    pages: tuple[ReviewedPage, ...],
    question: str,
    *,
    reader: PolicyCaptureReader,
    supplied_bytes: bytes,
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
    """Return only the exact reviewed answer from the current-policy operation."""
    try:
        return observe_current_scan_line(
            root, pages, question, reader=reader, supplied_bytes=supplied_bytes,
            restrictions=restrictions, authorize=authorize, inventory=inventory,
            allow_image=allow_image, request_id=request_id, model=model,
            projector_fingerprint=projector_fingerprint, config=config, transport=transport,
            budget=budget, end=end,
        ).answer
    finally:
        supplied_bytes = None


def observe_current_scan_line(
    root: str,
    pages: tuple[ReviewedPage, ...],
    question: str,
    *,
    reader: PolicyCaptureReader,
    supplied_bytes: bytes,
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
    """Observe the private disposition and available usage under current grants.

    The trusted, cooperative callbacks independently approve the exact reviewed
    pages and the selected image, question and producer. Each approval is
    bracketed by rereads of the same policy selection. Restrictions can narrow
    the admitted grants. The policy must bind the exact revision and canonical
    source scope before it can enter lookup. A terminal reread also guards
    misses and completed quotes with no usable line. The outcome carries no
    release authority. Optional layout approval is bracketed by the same
    policy selection and uses the exact question, choices and cutoff.
    """
    try:
        try:
            if (
                not callable(authorize) or not callable(allow_image)
                or (record_result is not None and not callable(record_result))
                or (approve_choices is not None and not callable(approve_choices))
            ):
                raise ValueError
            operation = _admit_online_operation_fixed_end(
                reader, supplied_bytes, end=end, operations=_OPERATIONS,
            )
        finally:
            supplied_bytes = None

        if (
            type(operation) is not OnlineOperationAdmission
            or operation.required_operations != _OPERATIONS
            or type(operation.admission) is not PolicyRequestAdmission
        ):
            raise ValueError
        admission = operation.admission
        grants = admission.grants
        if (
            admission._reader is not reader or admission._end != end
            or type(grants) is not Grants or not grants.corpora or not grants.versions
            or type(pages) is not tuple or not 1 <= len(pages) <= 32
        ):
            raise ValueError

        identities = tuple(_page_identity(page) for page in pages)
        coordinates = {
            (scope.revision_id, page.work.binding.page_number)
            for page, (scope, _, _) in zip(pages, identities, strict=True)
        }
        if len(coordinates) != len(pages) or monotonic() >= end:
            raise ValueError
        eligible = []
        for page, (scope, _, _) in zip(pages, identities, strict=True):
            rule = _find_rule(admission.policy.documents, scope.document_id)
            digest = fingerprint({
                "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
            })[7:]
            if rule is not None and (scope.revision_id, digest) in rule.admitted:
                eligible.append(page)

        def current(cutoff: float) -> bool:
            if type(cutoff) is not float or not isfinite(cutoff) or cutoff > end:
                return False
            remaining = (cutoff - monotonic()) * 1000
            return (
                remaining >= 1
                and admission.recheck(deadline_ms=min(int(remaining), _MAX_DEADLINE_MS)) is True
                and tuple(_page_identity(page) for page in pages) == identities
                and monotonic() < cutoff
            )

        def checked(callback):
            def approve(value, cutoff):
                if not current(cutoff):
                    return False
                allowed = callback(value, cutoff) is True
                return current(cutoff) and allowed

            return approve

        def checked_choices(page, candidate_question, choices, cutoff):
            if candidate_question is not question or not current(cutoff):
                raise ValueError
            allowed = approve_choices(page, candidate_question, choices, cutoff) is True
            if not current(cutoff):
                raise ValueError
            return allowed

        if not current(end):
            raise ValueError
        if not eligible:
            return ScanLineOutcome("no_hit", None, None)
        outcome = observe_scan_line(
            root, tuple(eligible), question, grants=grants, restrictions=restrictions,
            authorize=checked(authorize), inventory=inventory, allow_image=checked(allow_image),
            request_id=request_id, model=model, projector_fingerprint=projector_fingerprint,
            config=config, transport=transport, budget=budget, end=end,
            **({"approve_choices": checked_choices} if approve_choices is not None else {}),
            **({"record_result": record_result} if record_result is not None else {}),
        )
        if type(outcome) is ScanLineOutcome and current(end):
            return outcome
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
