"""Read one independently pinned declaration for an operator-owned reranker.

Version 1 is a UTF-8 JSON object of 1–65,536 bytes with unique members,
at most five container levels, and exactly these fields:

* `schema`: integer 1.
* `private_root`: approved absolute local worker directory reference.
* `client_exchange_cap`: finite number of seconds in (0, 120].
* `manifest`: complete JSON serialization of a ModelManifest, with all
  fields present in the manifest, its reranker lock, and any runtime
  metadata or qualification record. Nullable fields use explicit null.
  Manifest and nested record versions are integer 1. Qualification
  timestamps carry an explicit offset and metrics are finite numbers.
* `serving_scope`: all five TrustedServingScope string fields.
* `definition`: `artifact` (absolute tokenizer file reference), `sha256`
  (lowercase byte digest), `model_revision`, and `preprocessing`. The
  pair role and backend are fixed to reranker_pair and 0.21.4.
* `runtime`: exactly the absolute `root` and `packages` directory
  references. The native interpreter is fixed to python3.12.
* `limit`: the existing positive integer pair limit (up to 200,000).

Integer tokens have at most 16 digits and decimal tokens at most 64
characters. Schema versions and the pair limit require integer tokens.
The cap range is checked against the exact wire value. Nonfinite numbers and
decimal underflow to zero are refused.

The caller supplies the approved declaration pin independently. The checked
file owner enforces a private containing directory, an owned single-link
0400/0600 regular file, and the original finite monotonic end (at most
30 seconds remaining on entry). The native reader checks and releases the
referenced tokenizer file (1–32,000,000 bytes) before its bytes are hashed.
Path references follow the existing lexical grammar. The attachment owner
checks the worker root and the native runtime owner qualifies its runtime.
Current observations, serving gate evidence, and the warm check belong to
their existing owners. A declaration carries no executable selection.
"""

from decimal import Decimal
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from time import monotonic

from . import native_tokenizers as native
from . import private_evaluate_input_file as checked_file
from . import rerank_pair_admission as pairs
from . import rerank_profile_readiness as readiness
from .private_evaluate_declaration import _int_token
from .private_online_serving_job_batch_file import _check_structure, _reject_number, _unique_members
from .private_online_serving_operator_supply import RerankAttachmentInputs
from .private_policy_capture import _root_path_ok
from .schema import ModelManifest

__all__ = ["read_approved_serving_rerank_declaration"]

_MAX_BYTES = 64 * 1024
_SHA256 = re.compile(r"[0-9a-f]{64}")
_OFFSET_TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})"
)
_FIELDS = {
    "schema", "private_root", "client_exchange_cap", "manifest",
    "serving_scope", "definition", "runtime", "limit",
}
_SCOPE_FIELDS = {
    "profile", "code_identity", "runtime_identity", "artifact_sha256",
    "tokenizer_definition_fingerprint",
}
_DEFINITION_FIELDS = {"artifact", "sha256", "model_revision", "preprocessing"}
_RUNTIME_FIELDS = {"root", "packages"}
_MANIFEST_FIELDS = {"schema_version", "lock", "qualification"}
_LOCK_FIELDS = {
    "schema_version", "role", "model_name", "revision", "artifact_sha256",
    "license_name", "license_status", "tokenizer_revision", "pooling",
    "gguf", "projector", "runtime",
}
_QUALIFICATION_FIELDS = {
    "schema_version", "test_name", "recorded_at", "code_scope", "model_scope",
    "runtime_scope", "mode", "status", "metrics",
}


def _record(value, fields):
    if type(value) is not dict or value.keys() != fields:
        raise ValueError
    return value


def _version(value):
    if type(value) is not int or value != 1:
        raise ValueError


def _decimal(token):
    if len(token) > 64:
        raise ValueError
    return Decimal(token)


def _finite_number(value):
    if type(value) not in (int, Decimal):
        raise ValueError
    number = float(value)
    if not math.isfinite(number) or (number == 0 and value != 0):
        raise ValueError
    return number


def _manifest(row):
    _record(row, _MANIFEST_FIELDS)
    _version(row["schema_version"])
    lock = _record(row["lock"], _LOCK_FIELDS)
    _version(lock["schema_version"])
    if lock["role"] != readiness.RERANKER_ROLE or lock["gguf"] is not None:
        raise ValueError
    if lock["runtime"] is not None:
        _record(lock["runtime"], {"name", "version"})
    qualification = row["qualification"]
    if qualification is not None:
        _record(qualification, _QUALIFICATION_FIELDS)
        _version(qualification["schema_version"])
        timestamp = qualification["recorded_at"]
        if type(timestamp) is not str or _OFFSET_TIMESTAMP.fullmatch(timestamp) is None:
            raise ValueError
        metrics = qualification["metrics"]
        if metrics is not None:
            if type(metrics) is not dict:
                raise ValueError
            # Convert decimals only at fields that actually accept numbers.
            qualification["metrics"] = {
                name: _finite_number(value) for name, value in metrics.items()
            }
    wire = json.dumps(row, ensure_ascii=False, allow_nan=False).encode("utf-8")
    return ModelManifest.model_validate_json(wire, strict=True)


def _decode(raw):
    text = raw.decode("utf-8")
    _check_structure(text)
    row = _record(json.loads(
        text, object_pairs_hook=_unique_members, parse_int=_int_token,
        parse_float=_decimal, parse_constant=_reject_number,
    ), _FIELDS)
    _version(row["schema"])
    definition_row = _record(row["definition"], _DEFINITION_FIELDS)
    runtime_row = _record(row["runtime"], _RUNTIME_FIELDS)
    private_root = row["private_root"]
    artifact = definition_row["artifact"]
    root, packages = runtime_row["root"], runtime_row["packages"]
    if not all(_root_path_ok(path) for path in (private_root, artifact, root, packages)):
        raise ValueError
    cap = row["client_exchange_cap"]
    exchange_cap = _finite_number(cap)
    if not 0 < cap <= 120:
        raise ValueError

    scope_row = _record(row["serving_scope"], _SCOPE_FIELDS)
    scope = readiness.TrustedServingScope(**scope_row)
    readiness._validate_scope(scope)
    for value in scope_row.values():
        value.encode("utf-8")
    definition = native.Definition(
        artifact=Path(artifact), sha256=definition_row["sha256"],
        backend_version="0.21.4", role="reranker_pair",
        model_revision=definition_row["model_revision"],
        preprocessing=definition_row["preprocessing"],
    )
    limit = row["limit"]
    pairs._validate(definition, limit, ())
    manifest = _manifest(row["manifest"])
    if (
        manifest.lock.artifact_sha256 != scope.artifact_sha256
        or "sha256:" + pairs.definition_fingerprint(definition)
        != scope.tokenizer_definition_fingerprint
    ):
        raise ValueError

    return RerankAttachmentInputs(
        private_root=private_root, client_exchange_cap=exchange_cap,
        manifest=manifest, serving_scope=scope, definition=definition,
        runtime=native.Runtime(Path(root), Path(packages), "python3.12"), limit=limit,
        worker=None, gate_evidence={},
    )


def _verify_artifact(definition, end):
    if monotonic() >= end:
        raise ValueError
    raw = native._read_artifact(definition.artifact, native.Policy().max_artifact_bytes)
    if monotonic() >= end or not raw or sha256(raw).hexdigest() != definition.sha256:
        raise ValueError


def read_approved_serving_rerank_declaration(
    path: str | None,
    expected_sha256: str | None,
    end: float,
) -> RerankAttachmentInputs | None:
    """Return attachment inputs with fresh empty evidence, or None on refusal."""
    raw = result = None
    try:
        if type(expected_sha256) is not str or _SHA256.fullmatch(expected_sha256) is None:
            return None
        raw = checked_file._read_checked(path, end, _MAX_BYTES, checked_file.InputFileError)
        if sha256(raw).hexdigest() != expected_sha256:
            return None
        result = _decode(raw)
        _verify_artifact(result.definition, end)
        if monotonic() >= end:
            return None
        return result
    except Exception:
        return None
    finally:
        path = expected_sha256 = raw = result = None
