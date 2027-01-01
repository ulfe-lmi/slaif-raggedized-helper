"""Bind a genuine admitted serving answer to private visual lookup inputs."""

from dataclasses import dataclass, replace
from math import isfinite
from time import monotonic

from .private_online_query_restrictions import (
    QueryRestrictionNarrowing,
    compose_query_restrictions,
)
from .private_online_request import (
    MAX_FILTER_TOTAL_CHARS,
    MAX_INPUT_ITEMS,
    _admit_corpus_ids,
    _admit_narrowing,
    _admit_question,
)
from .private_online_request_body import OnlineRoute
from .private_online_route_admission import OnlineRouteAdmission, _admit_request_id
from .private_online_serving_answer import _bind_answer_handoff
from .private_online_serving_input import ServingInputHandoff
from .private_policy_capture import PolicyCaptureReader
from .private_policy_request import _MAX_DEADLINE_MS, _call_deadline_ms
from .provenance_records import Restrictions
from .raw_lexical_search import _authority
from .supplied_policy import SuppliedMatch, match_supplied

_OPERATIONS = ("answer", "sources:read")
_FAILURE = "private scan handoff refused"


@dataclass(frozen=True, slots=True, repr=False)
class ScanHandoff:
    admission: OnlineRouteAdmission
    question: str
    restrictions: Restrictions
    request_id: str
    end: float


def bind_scan_handoff(
    handoff: ServingInputHandoff,
    *,
    reader: PolicyCaptureReader,
    request_id: str,
    restrictions: Restrictions | None,
    end: float,
) -> ScanHandoff:
    """Bind the same reader and cutoff to a visual-only answer question.

    The trusted caller supplies the original serving handoff and any existing
    narrowing. The selected policy must remain current through composition.
    Only corpus and product-version filters are carried forward. The result
    conveys no new authority and carries no supplied credential or handoff.
    """
    supplied_bytes = None
    try:
        if (
            type(reader) is not PolicyCaptureReader or type(end) is not float
            or not isfinite(end) or not 0 < end - monotonic() <= _MAX_DEADLINE_MS / 1000
        ):
            raise ValueError
        _admit_request_id(request_id)
        admission = _bind_answer_handoff(handoff)
        operation = admission.operation
        record = operation.admission
        if (
            record._reader is not reader or admission.end != end
            or admission.request_id != request_id
            or type(operation.required_operations) is not tuple
            or operation.required_operations != _OPERATIONS
        ):
            raise ValueError
        supplied_bytes = handoff.supplied_form
        request = admission.request
        if request.route is not OnlineRoute.ANSWER or any(value is not None for value in (
            request.product, request.limit, request.retrieval_mode,
            request.history, request.response_language,
        )):
            raise ValueError
        question = _admit_question(request.question)
        corpora = request.corpus_ids
        if corpora is not None:
            if type(corpora) is not tuple or not 1 <= len(corpora) <= MAX_INPUT_ITEMS:
                raise ValueError
            corpora = tuple(sorted(set(_admit_corpus_ids(list(corpora)))))
        version = request.product_version
        versions = None if version is None else (
            _admit_narrowing(version, "product_version", MAX_FILTER_TOTAL_CHARS),
        )
        request_snapshot = replace(request)
        _, restrictions_snapshot = _authority(None, restrictions)
        if record.recheck(deadline_ms=_call_deadline_ms(end)) is not True:
            raise ValueError
        admitted_policy = record.policy
        matched = match_supplied(admitted_policy, supplied_bytes, _OPERATIONS)
        if type(matched) is not SuppliedMatch or (
            matched.principal_id, matched.grants, matched.operations,
            matched.policy_id, matched.authorization_status,
        ) != (
            record.principal_id, record.grants, record.operations,
            record.policy_id, record.authorization_status,
        ):
            raise ValueError
        narrowed = compose_query_restrictions(
            record, restrictions_snapshot, QueryRestrictionNarrowing(corpora, versions),
        )
        if (
            record.recheck(deadline_ms=_call_deadline_ms(end)) is not True
            or _bind_answer_handoff(handoff) is not admission
            or admission.operation is not operation or operation.admission is not record
            or operation.required_operations != _OPERATIONS
            or record._reader is not reader or admission.end != end
            or admission.request_id != request_id
            or handoff.supplied_form != supplied_bytes or admission.request != request_snapshot
            or record.policy is not admitted_policy or narrowed.policy_id != matched.policy_id
            or (record.principal_id, record.grants, record.operations, record.policy_id,
                record.authorization_status)
            != (matched.principal_id, matched.grants, matched.operations, matched.policy_id,
                matched.authorization_status)
            or _authority(None, restrictions)[1] != restrictions_snapshot
            or narrowed.end != end or monotonic() >= end
        ):
            raise ValueError
        return ScanHandoff(admission, question, narrowed.restrictions, request_id, admission.end)
    except Exception:
        pass
    finally:
        handoff = None
        supplied_bytes = None
    raise ValueError(_FAILURE) from None
