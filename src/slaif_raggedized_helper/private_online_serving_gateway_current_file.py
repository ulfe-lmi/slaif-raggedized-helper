"""Read one independently approved current Gateway observation."""

from hashlib import sha256
import json
import re
from time import monotonic

from . import private_evaluate_input_file as checked_file
from . import private_online_serving_status as status
from .private_online_serving_gateway import ServingGatewayEvidence
from .private_online_serving_job_batch_file import (
    _check_structure,
    _reject_number,
    _unique_members,
)
from .schema import QualificationRecord

__all__ = ["read_approved_serving_gateway_current"]

_MAX_BYTES = 16 * 1024
_SHA256 = re.compile(r"[0-9a-f]{64}")
_FIELDS = {
    "schema", "route_identity", "api", "policy_epoch", "runtime_scope", "ready", "qualification",
}


def _decode(raw: bytes) -> ServingGatewayEvidence:
    text = row = qualification = route = observation = runtime_scope = None
    try:
        text = raw.decode("utf-8", "strict")
        _check_structure(text)
        row = json.loads(text, object_pairs_hook=_unique_members, parse_constant=_reject_number)
        if (
            type(row) is not dict or row.keys() != _FIELDS
            or type(row["schema"]) is not int or row["schema"] != 1
            or type(row["api"]) is not str or row["api"] != status.GATEWAY_RESPONSES_API
        ):
            raise ValueError
        runtime_scope = row["runtime_scope"]
        status._scope(runtime_scope, status.ERROR_GATEWAY, 256)
        runtime_scope.encode("utf-8", "strict")
        qualification = row["qualification"]
        if qualification is not None:
            if (
                type(qualification) is not dict
                or type(qualification.get("schema_version", 1)) is not int
                or type(qualification.get("recorded_at")) is not str
            ):
                raise ValueError
            # Strict JSON admission supports the canonical aware timestamp and
            # preserves the record's own scope and qualification values.
            qualification = QualificationRecord.model_validate_json(
                json.dumps(qualification, allow_nan=False), strict=True,
            )
        route = status.RouteEvidence(row["route_identity"], row["api"], qualification)
        observation = status.GatewayObservation(
            row["route_identity"], row["policy_epoch"], row["ready"], route,
        )
        status._validate_gateway(observation)
        return ServingGatewayEvidence(observation, runtime_scope)
    finally:
        raw = text = row = qualification = route = observation = runtime_scope = None


def read_approved_serving_gateway_current(
    path: str | None,
    expected_sha256: str | None,
    end: float,
) -> ServingGatewayEvidence | None:
    """Read the exact approved bytes under the original serving startup end.

    The caller supplies the approved identity and current observation. The
    configured Gateway owner checks its applicability to the selected scope.
    """
    raw = result = None
    try:
        if type(path) is not str or type(expected_sha256) is not str:
            return None
        if _SHA256.fullmatch(expected_sha256) is None:
            return None
        raw = checked_file._read_checked(path, end, _MAX_BYTES, checked_file.InputFileError)
        if sha256(raw).hexdigest() != expected_sha256:
            return None
        result = _decode(raw)
        if monotonic() >= end:
            return None
        return result
    except (ValueError, RecursionError):
        return None
    finally:
        path = expected_sha256 = raw = result = None
