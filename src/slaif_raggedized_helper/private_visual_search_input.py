"""Bind reviewed visual search to the existing admitted request and policy."""

from dataclasses import dataclass, fields
from math import isfinite
from os import getpid
from time import monotonic

from .policy_selection import PolicySelection
from .private_online_http_body_read import _admit_envelope
from .private_online_http_envelope import HTTPRouteKind
from .private_online_operation_admission import OnlineOperationAdmission
from .private_online_query_restrictions import (
    QueryRestrictionNarrowing,
    QueryRestrictionSnapshot,
    compose_query_restrictions,
)
from .private_online_request import (
    MAX_FILTER_TOTAL_CHARS,
    MAX_INPUT_ITEMS,
    OnlineSearchRequest,
    _admit_corpus_ids,
    _admit_limit,
    _admit_narrowing,
    _admit_question,
)
from .private_online_request_body import OnlineRoute
from .private_online_route_admission import (
    ROUTE_OPERATIONS,
    OnlineRouteAdmission,
    _admit_request_id,
)
from .private_online_serving_input import ServingInputHandoff
from .private_policy_capture import PolicyCaptureReader
from .private_policy_request import _MAX_DEADLINE_MS, PolicyRequestAdmission, _call_deadline_ms
from .private_visual_lookup import ReviewedPage, _page_identity
from .provenance_records import Restrictions, reader_allows
from .raw_lexical_search import _authority
from .schema import fingerprint
from .supplied_policy import SuppliedMatch, SuppliedPolicy, match_supplied
from .supplied_policy_eligibility import _find_rule

__all__ = ("VisualSearchInput", "bind_visual_search", "eligible_pages")

_OPERATIONS = ROUTE_OPERATIONS[OnlineRoute.SEARCH]
_MODE = "reviewed_scan_lexical"
_FAILURE = "private visual search input refused"


@dataclass(frozen=True, slots=True, repr=False)
class VisualSearchInput:
    admission: OnlineRouteAdmission
    question: str
    restrictions: Restrictions
    limit: int

    def __repr__(self) -> str:
        return "VisualSearchInput(<redacted>)"


def _live_end(end):
    return type(end) is float and isfinite(end) and 0 < end - monotonic() <= _MAX_DEADLINE_MS / 1000


def _search_parts(admission, end):
    if (
        type(admission) is not OnlineRouteAdmission or admission.route is not OnlineRoute.SEARCH
        or type(admission.end) is not float or admission.end != end
        or type(admission.request) is not OnlineSearchRequest
        or admission.request.route is not OnlineRoute.SEARCH
        or type(admission.operation) is not OnlineOperationAdmission
    ):
        raise ValueError
    operation = admission.operation
    record = operation.admission
    required = operation.required_operations
    if (
        type(required) is not tuple or len(required) != len(_OPERATIONS)
        or any(type(value) is not str for value in required) or required != _OPERATIONS
        or type(record) is not PolicyRequestAdmission
        or type(record._end) is not float or record._end != end
        or type(record._owner_pid) is not int or record._owner_pid != getpid()
        or record._invalid is not False
        or type(record.policy) is not SuppliedPolicy
        or type(record.policy_id) is not str or type(record.policy.policy_id) is not str
        or record.policy.policy_id != record.policy_id
        or type(record.principal_id) is not str or type(record.authorization_status) is not str
        or type(record.operations) is not tuple
        or any(type(value) is not str for value in record.operations)
        or type(record.selection) is not PolicySelection
        or type(record.selection.generation) is not int or record.selection.generation < 1
        or type(record._expected_selection_bytes) is not bytes
        or type(record.selection.selection_bytes) is not bytes
        or record.selection.selection_bytes != record._expected_selection_bytes
    ):
        raise ValueError
    return admission.request, operation, record


def _values(record):
    return tuple(getattr(record, field.name) for field in fields(record))


def _principal(record):
    return (
        record.principal_id, record.grants, record.operations, record.policy_id,
        record.authorization_status,
    )


def bind_visual_search(
    handoff: ServingInputHandoff, *, reader: PolicyCaptureReader, request_id: str,
    restrictions: Restrictions | None, end: float,
) -> VisualSearchInput:
    """Bind the existing search admission without a second policy admission.

    The caller owns the genuine input, trusted reader and original end. Only
    supported search fields and the effective narrowing are projected. The
    bound value carries no supplied bytes, slot, store or release approval.
    """
    supplied = None
    try:
        if (
            type(handoff) is not ServingInputHandoff or type(reader) is not PolicyCaptureReader
            or not _live_end(end) or type(handoff.end) is not float or handoff.end != end
        ):
            raise ValueError
        _admit_request_id(request_id)
        envelope, handoff_end = handoff.envelope, handoff.end
        _admit_envelope(envelope)
        consumed, suffix, supplied = (
            handoff.consumed_prefix_bytes, handoff.unconsumed_suffix, handoff.supplied_form,
        )
        if (
            envelope.route is not HTTPRouteKind.SEARCH or envelope.body_length < 1
            or type(consumed) is not int or type(suffix) is not bytes
            or consumed != min(envelope.body_length, consumed + len(suffix))
            or consumed < 0 or type(supplied) is not bytes
        ):
            raise ValueError
        admission = handoff.route_admission
        request, operation, record = _search_parts(admission, end)
        if (
            type(admission.request_id) is not str or admission.request_id != request_id
            or record._reader is not reader or request.product is not None
            or (request.retrieval_mode is not None and (
                type(request.retrieval_mode) is not str or request.retrieval_mode != _MODE
            ))
        ):
            raise ValueError
        question = _admit_question(request.question)
        limit = 5 if request.limit is None else _admit_limit(request.limit, 32)
        corpora = request.corpus_ids
        if corpora is not None:
            if type(corpora) is not tuple or not 1 <= len(corpora) <= MAX_INPUT_ITEMS:
                raise ValueError
            corpora = tuple(sorted(set(_admit_corpus_ids(list(corpora)))))
        version = request.product_version
        versions = None if version is None else (
            _admit_narrowing(version, "product_version", MAX_FILTER_TOTAL_CHARS),
        )

        grants, narrowing = _authority(record.grants, restrictions)
        owners = (envelope, admission, request, operation, record, record.selection)
        original = tuple(_values(owner) for owner in owners)

        def unchanged():
            return (
                monotonic() < end and handoff.envelope is envelope and handoff.end is handoff_end
                and handoff.route_admission is admission and handoff.supplied_form is supplied
                and handoff.consumed_prefix_bytes is consumed
                and handoff.unconsumed_suffix is suffix
                and all(
                    all(a is b for a, b in zip(_values(owner), snapshot, strict=True))
                    for owner, snapshot in zip(owners, original, strict=True)
                )
                and _authority(record.grants, restrictions) == (grants, narrowing)
                and monotonic() < end
            )

        if record.recheck(deadline_ms=_call_deadline_ms(end)) is not True or not unchanged():
            raise ValueError
        matched = match_supplied(record.policy, supplied, _OPERATIONS)
        if (
            type(matched) is not SuppliedMatch or not unchanged()
            or _principal(record) != _principal(matched)
        ):
            raise ValueError
        narrowed = compose_query_restrictions(
            record, narrowing, QueryRestrictionNarrowing(corpora, versions),
        )
        if (
            not unchanged() or record.recheck(deadline_ms=_call_deadline_ms(end)) is not True
            or not unchanged() or type(narrowed) is not QueryRestrictionSnapshot
            or type(narrowed.restrictions) is not Restrictions
            or narrowed.policy_id != matched.policy_id or narrowed.end != end
        ):
            raise ValueError
        return VisualSearchInput(admission, question, narrowed.restrictions, limit)
    except Exception:
        pass
    finally:
        handoff = supplied = suffix = None
    raise ValueError(_FAILURE) from None


def eligible_pages(
    bound: VisualSearchInput, pages: tuple[ReviewedPage, ...],
) -> tuple[ReviewedPage, ...]:
    """Filter the approved roster before scoring, preserving original objects and order.

    This is a local check of the bound grants and exact policy document rules.
    The caller owns fresh policy checks around review, source work and release.
    An empty eligible subset is a valid result.
    """
    try:
        if (
            type(bound) is not VisualSearchInput
            or type(pages) is not tuple or not 1 <= len(pages) <= 32
        ):
            raise ValueError
        admission = bound.admission
        if type(admission) is not OnlineRouteAdmission or not _live_end(admission.end):
            raise ValueError
        _, _, record = _search_parts(admission, admission.end)
        grants, restrictions = _authority(record.grants, bound.restrictions)
        if grants is None or restrictions is None:
            raise ValueError
        eligible = []
        coordinates = set()
        for page in pages:
            if monotonic() >= admission.end:
                raise ValueError
            scope, _, _ = _page_identity(page)
            coordinate = (scope.revision_id, page.work.binding.page_number)
            if coordinate in coordinates:
                raise ValueError
            coordinates.add(coordinate)
            if not reader_allows(scope, grants, restrictions):
                continue
            rule = _find_rule(record.policy.documents, scope.document_id)
            digest = fingerprint({
                "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
            })[7:]
            if rule is not None and (scope.revision_id, digest) in rule.admitted:
                eligible.append(page)
        if monotonic() < admission.end:
            return tuple(eligible)
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
