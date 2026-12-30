"""Checked private v1 launch plans for online serving.

A plan is a UTF-8 JSON object of at most 64 KiB with exactly these members:

* ``schema`` is integer 1.
* ``declaration_path`` and ``config_path`` are the existing operator paths.
* ``batch``, ``annotation``, ``rerank``, ``gateway_current`` and
  ``rerank_current`` are objects with exactly ``path`` and ``sha256``.
* ``count`` is a positive integer at most 60. ``budget`` and
  ``output_reserve`` are positive integers totaling at most 32,768.
  ``deadline_ms`` is a positive integer at most 30,000.

All paths use the serving absolute path grammar. All pins are bare
lowercase SHA-256 digests. Object members are unique after JSON decoding.
The two object levels hold only the declared paths, pins and integers.

The caller supplies the approved plan location and an independent pin over
the exact plan bytes. The checked private reader owns filesystem admission
and descriptor cleanup. The caller's original monotonic end covers that
work and final validation. The plan's deadline value is a launch ceiling
for the later consumer. The checks are cooperative.

A returned plan carries lexical references. Their respective owners admit
the declaration and configuration separately and check the five referenced
files against their pins when used. Actual configuration and model limits
are checked by the later consumer. The record carries no open resources.
"""

from dataclasses import dataclass
from hashlib import sha256
import json
import re
from time import monotonic

from . import private_evaluate_input_file as checked_file
from .config import ServingStoreRootsConfig
from .private_online_serving_operator_input import _check_depth, _reject_number, _unique_members

__all__ = ("ApprovedServingPlan", "ServingPlanReference", "read_approved_serving_plan")

_MAX_BYTES = 64 * 1024
_SHA256 = re.compile(r"[0-9a-f]{64}")
_PATH_FIELDS = ("declaration_path", "config_path")
_REFERENCE_FIELDS = ("batch", "annotation", "rerank", "gateway_current", "rerank_current")
_MAX_TOTAL_BUDGET = 32_768
_LIMITS = {
    "schema": 1,
    "count": 60,
    "budget": _MAX_TOTAL_BUDGET,
    "output_reserve": _MAX_TOTAL_BUDGET,
    "deadline_ms": 30_000,
}
_FIELDS = {*_PATH_FIELDS, *_REFERENCE_FIELDS, *_LIMITS}


@dataclass(frozen=True, slots=True, repr=False)
class ServingPlanReference:
    """One private file location and its exact byte pin."""

    path: str
    sha256: str

    def __repr__(self) -> str:
        return "ServingPlanReference(<redacted>)"


@dataclass(frozen=True, slots=True, repr=False)
class ApprovedServingPlan:
    """A complete admitted private launch plan."""

    schema: int
    declaration_path: str
    config_path: str
    batch: ServingPlanReference
    annotation: ServingPlanReference
    rerank: ServingPlanReference
    gateway_current: ServingPlanReference
    rerank_current: ServingPlanReference
    count: int
    budget: int
    output_reserve: int
    deadline_ms: int

    def __repr__(self) -> str:
        return "ApprovedServingPlan(<redacted>)"


def _positive_integer(token: str) -> int:
    if token.startswith("-") or len(token) > 5:
        raise ValueError
    return int(token)


def _valid_pin(value: object) -> bool:
    return type(value) is str and _SHA256.fullmatch(value) is not None


def _reference(record: object) -> ServingPlanReference:
    if type(record) is not dict or record.keys() != {"path", "sha256"}:
        raise ValueError
    ServingStoreRootsConfig._check_path(record["path"])
    if not _valid_pin(record["sha256"]):
        raise ValueError
    return ServingPlanReference(**record)


def _decode(raw: bytes) -> ApprovedServingPlan:
    text = record = None
    try:
        text = raw.decode("utf-8", "strict")
        # The operator declaration shares this two-level JSON nesting bound.
        _check_depth(text)
        record = json.loads(
            text,
            object_pairs_hook=_unique_members,
            parse_int=_positive_integer,
            parse_float=_reject_number,
            parse_constant=_reject_number,
        )
        if type(record) is not dict or record.keys() != _FIELDS:
            raise ValueError
        for field, maximum in _LIMITS.items():
            value = record[field]
            if type(value) is not int or not 1 <= value <= maximum:
                raise ValueError
        if record["budget"] + record["output_reserve"] > _MAX_TOTAL_BUDGET:
            raise ValueError
        for field in _PATH_FIELDS:
            ServingStoreRootsConfig._check_path(record[field])
        for field in _REFERENCE_FIELDS:
            record[field] = _reference(record[field])
        return ApprovedServingPlan(**record)
    finally:
        raw = text = record = None


def read_approved_serving_plan(
    path: str, expected_sha256: str, end: float,
) -> ApprovedServingPlan | None:
    """Return one complete plan, or None on ordinary refusal.

    The checked reader requires a finite float end within the next 30
    seconds. The same end is checked after plan validation. Interruption
    keeps its identity.
    """
    raw = result = None
    try:
        if not _valid_pin(expected_sha256):
            return None
        raw = checked_file._read_checked(path, end, _MAX_BYTES, checked_file.InputFileError)
        if sha256(raw).hexdigest() != expected_sha256:
            return None
        result = _decode(raw)
        if monotonic() < end:
            return result
    except Exception:
        return None
    finally:
        path = expected_sha256 = raw = result = None
    return None
