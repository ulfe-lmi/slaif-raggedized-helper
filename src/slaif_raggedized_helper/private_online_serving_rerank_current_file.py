"""Read independently approved current reranker observations for private startup.

The UTF-8 v1 JSON object has exactly `schema` (integer 1), `worker` (null
or an object with all eight WorkerObservation fields), and `gate_evidence`
(an object keyed by any subset of RERANK-01 and V100-MEM-01). Each gate value
is a strict QualificationRecord with an offset-aware timestamp and a test
name equal to its key. Duplicate members are refused throughout.
"""

from dataclasses import dataclass, field
from hashlib import sha256
import json
import re
from time import monotonic

from . import private_evaluate_input_file as checked_file
from . import rerank_profile_readiness as readiness
from .private_online_serving_job_batch_file import (
    _check_structure,
    _reject_number,
    _unique_members,
)
from .schema import QualificationRecord

__all__ = ["ServingRerankCurrentEvidence", "read_approved_serving_rerank_current"]

_MAX_BYTES = 32 * 1024
_SHA256 = re.compile(r"[0-9a-f]{64}")
_FIELDS = {"schema", "worker", "gate_evidence"}
_WORKER_FIELDS = {
    "profile", "model_revision", "model_artifact_sha256", "tokenizer_revision",
    "observed_tokenizer_definition_fingerprint", "epoch", "running", "warmed",
}


@dataclass(frozen=True, slots=True)
class ServingRerankCurrentEvidence:
    """Admitted observations with a content-free representation."""

    worker: readiness.WorkerObservation | None = field(repr=False)
    gate_evidence: dict[str, QualificationRecord] = field(repr=False)


def _decode(raw: bytes) -> ServingRerankCurrentEvidence:
    text = row = worker_row = worker = gate_rows = gates = gate_row = record = None
    try:
        text = raw.decode("utf-8", "strict")
        _check_structure(text)
        row = json.loads(text, object_pairs_hook=_unique_members, parse_constant=_reject_number)
        if (
            type(row) is not dict or row.keys() != _FIELDS
            or type(row["schema"]) is not int or row["schema"] != 1
        ):
            raise ValueError
        worker_row = row["worker"]
        if worker_row is not None:
            if type(worker_row) is not dict or worker_row.keys() != _WORKER_FIELDS:
                raise ValueError
            worker = readiness.WorkerObservation(**worker_row)
            readiness._validate_observation(worker)
            for value in worker_row.values():
                if type(value) is str:
                    value.encode("utf-8", "strict")

        gate_rows = row["gate_evidence"]
        if type(gate_rows) is not dict or not gate_rows.keys() <= set(readiness.REQUIRED_GATE_IDS):
            raise ValueError
        gates = {}
        for gate_id, gate_row in gate_rows.items():
            if (
                type(gate_row) is not dict
                or type(gate_row.get("schema_version", 1)) is not int
                or type(gate_row.get("recorded_at")) is not str
            ):
                raise ValueError
            # Strict JSON validation handles the wire timestamp. UTF-8 encoding
            # also rejects lone surrogates in escaped JSON strings and keys.
            record = QualificationRecord.model_validate_json(
                json.dumps(gate_row, ensure_ascii=False, allow_nan=False).encode("utf-8"),
                strict=True,
            )
            if record.test_name != gate_id:
                raise ValueError
            gates[gate_id] = record
        return ServingRerankCurrentEvidence(worker, gates)
    finally:
        raw = text = row = worker_row = worker = value = None
        gate_rows = gates = gate_row = record = None


def read_approved_serving_rerank_current(
    path: str | None,
    expected_sha256: str | None,
    end: float,
) -> ServingRerankCurrentEvidence | None:
    """Read up to 32 KiB of exact approved bytes under the original startup end.

    The caller supplies the path and independently approved lowercase SHA-256.
    A valid null worker still produces evidence. A refused input returns None.
    Startup owns the independent trusted scope, pinned manifest, native definition,
    readiness assessment, and live warm check.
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
