"""Read one independently approved serving job batch under the caller's end."""

from hashlib import sha256
import json
from time import monotonic

from . import private_evaluate_input_file as checked_file
from . import private_online_serving_job_inputs as job_inputs
from .private_online_serving_owner_inventory import _MAX_ROWS, _PLAN_DIGEST
from .schema import Capability, ModelIdentity

__all__ = ["ServingJobBatchFileRefused", "read_approved_serving_job_batch"]

# 128 compact rows fit even with ASCII escapes at both path and model limits.
_MAX_BYTES = 5 * 1024**2
_MAX_DEPTH = 5
# Including its array separator, a full row uses at most 30 in schema 1
# and 32 in schema 2 (one extra member).
_MAX_SEPARATORS = 32 * _MAX_ROWS + 8
_MAX_UNSIGNED = (1 << 64) - 1
_TOP_FIELDS = {"schema", "jobs"}
_ROW_FIELDS = {
    "declaration_path", "job_id", "chunk_id", "bundle_id", "plan_sha256",
    "model", "output_reserve", "journal_root", "journal_identity",
}
_ROW_FIELDS_V2 = _ROW_FIELDS | {"native_page_sha256"}
_MODEL_FIELDS = {"name", "adapter", "revision", "declared_capabilities"}


class ServingJobBatchFileRefused(ValueError):
    """Fixed private failure for an ordinary batch file refusal."""

    def __init__(self) -> None:
        super().__init__("private serving job batch file refused")


def _check_structure(text: str) -> None:
    depth = separators = 0
    quoted = escaped = False
    try:
        for char in text:
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == '"':
                quoted = True
            elif char in "[{":
                depth += 1
                if depth > _MAX_DEPTH:
                    raise ValueError
            elif char in "]}":
                depth -= 1
                if depth < 0:
                    raise ValueError
            elif char in ",:":
                separators += 1
                if separators > _MAX_SEPARATORS:
                    raise ValueError
    finally:
        text = None


def _unique_members(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def _unsigned(token: str) -> int:
    if token.startswith("-") or len(token) > 20:
        raise ValueError
    value = int(token)
    if value > _MAX_UNSIGNED:
        raise ValueError
    return value


def _reject_number(_token: str) -> None:
    raise ValueError


def _model(record: object) -> ModelIdentity:
    if type(record) is not dict or record.keys() != _MODEL_FIELDS:
        raise ValueError
    capabilities = record["declared_capabilities"]
    if (type(capabilities) is not list or len(capabilities) > len(Capability)
            or any(type(value) is not str for value in capabilities)):
        raise ValueError
    declared = frozenset(Capability(value) for value in capabilities)
    if len(declared) != len(capabilities):
        raise ValueError
    name = record["name"]
    adapter = record["adapter"]
    revision = record["revision"]
    if (type(name) is not str or (adapter is not None and type(adapter) is not str)
            or (revision is not None and type(revision) is not str)):
        raise ValueError
    for value in (name, adapter, revision):
        if value is not None:
            value.encode("utf-8", "strict")
    return ModelIdentity(name=name, adapter=adapter, revision=revision,
                         declared_capabilities=declared)


def _row(record: object, fields: set[str]) -> job_inputs.ApprovedServingJobInput:
    if type(record) is not dict or record.keys() != fields:
        raise ValueError
    identity = record["journal_identity"]
    if type(identity) is not list or len(identity) != 2:
        raise ValueError
    return job_inputs.ApprovedServingJobInput(**(record | {
        "model": _model(record["model"]),
        "journal_identity": tuple(identity),
    }))


def _decode(raw: bytes) -> tuple[job_inputs.ApprovedServingJobInput, ...]:
    try:
        if type(raw) is not bytes or not 1 <= len(raw) <= _MAX_BYTES:
            raise ValueError
        text = raw.decode("utf-8", "strict")
        _check_structure(text)
        record = json.loads(
            text, object_pairs_hook=_unique_members, parse_int=_unsigned,
            parse_float=_reject_number, parse_constant=_reject_number,
        )
        if (type(record) is not dict or record.keys() != _TOP_FIELDS
                or type(record["schema"]) is not int or record["schema"] not in (1, 2)):
            raise ValueError
        jobs = record["jobs"]
        if type(jobs) is not list or not 0 < len(jobs) <= _MAX_ROWS:
            raise ValueError
        schema = record["schema"]
        fields = _ROW_FIELDS if schema == 1 else _ROW_FIELDS_V2
        rows = tuple(_row(job, fields) for job in jobs)
        if schema == 2 and all(row.native_page_sha256 is None for row in rows):
            raise ValueError
        return rows
    finally:
        raw = text = record = jobs = rows = None


def read_approved_serving_job_batch(
    path: str,
    expected_sha256: str,
    end: float,
) -> tuple[job_inputs.ApprovedServingJobInput, ...]:
    """Read exact pinned bytes and transfer a complete ordered tuple.

    Both schemas have exactly the schema and jobs members. Schema 1 uses the
    original job fields. Schema 2 adds a required native_page_sha256 member
    to each job, either a bare lowercase SHA-256 digest or null. At least one
    job in a schema 2 batch must have a digest.

    Approval and the association with selected startup belong to the caller.
    The supplied digest verifies byte identity only.
    """
    try:
        if type(expected_sha256) is not str or _PLAN_DIGEST.fullmatch(expected_sha256) is None:
            raise ValueError
        raw = checked_file._read_checked(path, end, _MAX_BYTES, ServingJobBatchFileRefused)
        if sha256(raw).hexdigest() != expected_sha256:
            raise ValueError
        result = _decode(raw)
        job_inputs._admit_references(result)
        if monotonic() >= end:
            raise ValueError
        return result
    except Exception:
        pass
    finally:
        path = expected_sha256 = raw = result = None
    raise ServingJobBatchFileRefused() from None
