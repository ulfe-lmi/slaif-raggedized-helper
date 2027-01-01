"""Private operator plan for offline inspection and caller-owned cold assembly."""

import hashlib
import json
import math
import platform
import sys
import unicodedata
from concurrent.futures import CancelledError
from enum import StrEnum
from importlib import metadata
from pathlib import Path
from time import monotonic

from . import gpu_worker_protocol
from . import native_tokenizers as native
from .embedding_artifacts import _digest
from .gpu_device_lease import _UUID, DeviceLease
from .private_evaluate_input_file import _SERVING_DECLARATION_CAP, read_serving_declaration
from .private_policy_capture import _root_path_ok
from .private_rerank_artifacts import _MODEL
from .private_rerank_owned_worker import RerankOwnedWorker, _check_native_inputs
from .private_rerank_worker import PrivateRerankWorker
from .rerank_pair_admission import definition_fingerprint
from .schema import ModelLock
from .tokenizer_session import _MAX_PAIR_IDS

_PATH_FIELDS = (
    "classifier_directory", "tokenizer_artifact", "native_runtime_root",
    "native_packages_root", "private_socket_root",
)
_DIGEST_FIELDS = (
    "classifier_artifact_sha256", "classifier_config_sha256", "tokenizer_artifact_sha256",
)
_FIELDS = {
    *_PATH_FIELDS, *_DIGEST_FIELDS, "schema_version", "classifier_name",
    "classifier_revision", "tokenizer_revision", "tokenizer_preprocessing",
    "expected_tokenizer_fingerprint", "native_python", "device_uuid", "authorized_uid",
    "pair_limit", "batch_ceiling", "warm_query", "warm_passage",
}


class RerankPlanError(ValueError):
    """Fixed refusal to return a cold worker from an operator plan."""

    def __init__(self) -> None:
        super().__init__("private reranker plan refused")


class RerankPlanInspection(StrEnum):
    """Fixed outcomes for the offline input check."""

    INPUTS_CHECKED = "inputs checked"
    INPUTS_UNAVAILABLE = "inputs unavailable"


def _check_end(end: float) -> None:
    if type(end) is not float or not math.isfinite(end) or not monotonic() < end:
        raise ValueError


def _path_ok(path: object) -> bool:
    return _root_path_ok(path) and "\\" not in path and ":" not in path


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def _invalid_number(_text: str) -> None:
    raise ValueError


def _decode_plan(raw: bytes) -> dict:
    plan = json.loads(
        raw.decode("utf-8"), object_pairs_hook=_unique_object,
        parse_float=_invalid_number, parse_constant=_invalid_number,
    )
    if type(plan) is not dict or plan.keys() != _FIELDS:
        raise ValueError
    if type(plan["schema_version"]) is not int or plan["schema_version"] != 1:
        raise ValueError
    if any(not _path_ok(plan[key]) for key in _PATH_FIELDS):
        raise ValueError
    if any(not _digest(plan[key], 64) for key in _DIGEST_FIELDS):
        raise ValueError
    if (
        plan["classifier_name"] != _MODEL
        or not _digest(plan["classifier_revision"], 40)
        or plan["tokenizer_revision"] != plan["classifier_revision"]
        or plan["native_python"] not in ("python3.12", "python3.14")
        or type(plan["device_uuid"]) is not str
        or _UUID.fullmatch(plan["device_uuid"]) is None
    ):
        raise ValueError
    preprocessing = plan["tokenizer_preprocessing"]
    if (
        type(preprocessing) is not str or not 1 <= len(preprocessing) <= 256
        or not preprocessing.strip()
        or any(unicodedata.category(char) in ("Cc", "Cs") for char in preprocessing)
    ):
        raise ValueError
    fingerprint = plan["expected_tokenizer_fingerprint"]
    if (
        type(fingerprint) is not str or not fingerprint.startswith("sha256:")
        or not _digest(fingerprint[7:], 64)
    ):
        raise ValueError
    uid, limit, batch = plan["authorized_uid"], plan["pair_limit"], plan["batch_ceiling"]
    if (
        type(uid) is not int or not 0 <= uid < 2**32
        or type(limit) is not int or not 1 <= limit <= _MAX_PAIR_IDS
        or type(batch) is not int or batch not in (1, 2, 4, 8)
    ):
        raise ValueError
    if any(
        type(text) is not str or not text.strip()
        or len(text.encode("utf-8")) > _SERVING_DECLARATION_CAP
        for text in (plan["warm_query"], plan["warm_passage"])
    ):
        raise ValueError
    return plan


def _read_pinned_plan(
    path: str, plan_sha256: str, end: float,
) -> tuple[dict, ModelLock, native.Definition, native.Runtime]:
    if not _path_ok(path) or type(plan_sha256) is not str or not _digest(plan_sha256, 64):
        raise ValueError
    _check_end(end)
    raw = read_serving_declaration(path, end)
    _check_end(end)
    if hashlib.sha256(raw).hexdigest() != plan_sha256:
        raise ValueError
    _check_end(end)
    plan = _decode_plan(raw)
    _check_end(end)
    lock = ModelLock(
        role="reranker",
        model_name=plan["classifier_name"],
        revision=plan["classifier_revision"],
        artifact_sha256=plan["classifier_artifact_sha256"],
        tokenizer_revision=plan["tokenizer_revision"],
    )
    definition = native.Definition(
        artifact=Path(plan["tokenizer_artifact"]),
        sha256=plan["tokenizer_artifact_sha256"],
        backend_version="0.21.4",
        role="reranker_pair",
        model_revision=plan["tokenizer_revision"],
        preprocessing=plan["tokenizer_preprocessing"],
    )
    runtime = native.Runtime(
        root=Path(plan["native_runtime_root"]),
        packages=Path(plan["native_packages_root"]),
        python=plan["native_python"],
    )
    _check_end(end)
    if "sha256:" + definition_fingerprint(definition) != plan["expected_tokenizer_fingerprint"]:
        raise ValueError
    _check_end(end)
    return plan, lock, definition, runtime


def inspect_private_rerank_plan(
    path: str, *, plan_sha256: str, end: float,
) -> RerankPlanInspection:
    """Check approved offline inputs within the caller's original monotonic end."""
    ambient = sys.exception()
    interruption = None
    try:
        _check_end(end)
        _, _, definition, runtime = _read_pinned_plan(path, plan_sha256, end)
        if platform.python_implementation() != "CPython" or sys.version_info[:2] != (3, 12):
            raise ValueError
        profile_lock = gpu_worker_protocol._profile_path(Path(__file__).resolve().parent)
        _check_end(end)
        packages = Path(metadata.distribution("torch").locate_file(""))
        _check_end(end)
        gpu_worker_protocol.profile(profile_lock, packages)
        _check_end(end)
        _check_native_inputs(definition, runtime)
        _check_end(end)
        return RerankPlanInspection.INPUTS_CHECKED
    except (CancelledError, InterruptedError):
        raise
    except native.TokenizerPrerequisiteError as error:
        # The native argv check wraps OSError, including InterruptedError.
        if error.__context__ is not ambient and isinstance(error.__context__, InterruptedError):
            interruption = error.__context__
    except Exception:
        pass
    if interruption is not None:
        raise interruption
    return RerankPlanInspection.INPUTS_UNAVAILABLE


def assemble_private_rerank_plan(
    path: str, *, plan_sha256: str, owner: RerankOwnedWorker, lease: DeviceLease, end: float,
) -> PrivateRerankWorker:
    """Read an approved pinned plan and return the exact owner's cold borrow.

    The caller retains the owner and live lease through every outcome,
    including an interruption or expiry after assembly. Approval of the
    plan, runtime, artifact licenses and qualification stays with the caller.
    """
    try:
        _check_end(end)
        if type(owner) is not RerankOwnedWorker or type(lease) is not DeviceLease:
            raise ValueError
        plan, lock, definition, runtime = _read_pinned_plan(path, plan_sha256, end)
        worker = owner.assemble(
            plan["classifier_directory"], lock, config_sha256=plan["classifier_config_sha256"],
            lease=lease, expected_device_uuid=plan["device_uuid"], end=end,
            private_root=plan["private_socket_root"], authorized_uid=plan["authorized_uid"],
            definition=definition,
            expected_tokenizer_fingerprint=plan["expected_tokenizer_fingerprint"], runtime=runtime,
            pair_limit=plan["pair_limit"], batch_ceiling=plan["batch_ceiling"],
            warm_query=plan["warm_query"], warm_passage=plan["warm_passage"],
        )
        if (
            type(worker) is not PrivateRerankWorker or worker._startup_attempted
            or worker._opened or worker._draining
        ):
            raise ValueError
        _check_end(end)
        return worker
    except (CancelledError, InterruptedError):
        raise
    except Exception:
        pass
    raise RerankPlanError() from None
