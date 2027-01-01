"""Admit and prepare one private serving operator declaration."""

from __future__ import annotations

import json
import math
import re
import sys
import time
from dataclasses import dataclass

from . import config as cfg
from .rerank_profile_readiness import SELECTION_SELECTED, select_profiles
from .schema import MAX_INPUT_CHARS

__all__ = ("OperatorInput", "OperatorInputRefused", "PreparedOperatorInput", "admit", "prepare")

_MESSAGE = "private serving operator input refused"
# The unit test tracks the route's authoritative cap without loading serving dependencies here.
_MAX_OPERATION_DURATION_SECONDS = 30.0
_MAX_RAW_BYTES = 16_384
_MAX_LIST_ITEMS = 64
_MAX_GENERATION = 2**63 - 1
_MAX_INT_DIGITS = len(str(max(sys.maxsize, _MAX_GENERATION)))
_SNAPSHOT_ID = re.compile(r"sha256:[0-9a-f]{64}")
_PATH_FIELDS = ("policy_root", "encoder_declaration")
_TEXT_LIMITS = {
    "query_profile": 128,
    "rerank_profile": 128,
    "code_scope": 128,
    "model_scope": 256,
    "runtime_scope": 256,
}
# The route, slot and transport limits fit the declaration's signed size
# range. The result, response language and source limits mirror their owners
# without importing serving, generation or store modules.
_INT_RANGES = {
    "version": (1, 1),
    "expected_generation": (1, _MAX_GENERATION),
    "head_bound_bytes": (1, sys.maxsize),
    "read_bound_bytes": (1, sys.maxsize),
    "body_ceiling_bytes": (1, sys.maxsize),
    "body_cap_bytes": (1, sys.maxsize),
    "send_chunk_bytes": (1, sys.maxsize),
    "byte_ceiling": (1, sys.maxsize),
    "default_result_count": (1, 60),
    "max_result_count": (1, 60),
    "total_slots": (1, sys.maxsize),
    "per_principal_slots": (1, sys.maxsize),
    "address_capacity": (1, 4_096),
    "aggregate_read_cap": (0, 128 * (64 * 1024**2)),
}
_LIST_LIMITS = {
    "supported_retrieval_modes": MAX_INPUT_CHARS,
    "supported_response_languages": 128,
}
_FIELDS = (
    {"expected_snapshot_id", *_PATH_FIELDS}
    | _TEXT_LIMITS.keys()
    | _INT_RANGES.keys()
    | _LIST_LIMITS.keys()
)


class OperatorInputRefused(ValueError):
    """Fixed private refusal of declaration or preparation."""

    def __init__(self) -> None:
        super().__init__(_MESSAGE)


@dataclass(frozen=True, slots=True, repr=False)
class OperatorInput:
    """Finite declarations and approved references for existing serving owners."""

    version: int
    expected_snapshot_id: str
    expected_generation: int
    query_profile: str
    rerank_profile: str
    code_scope: str
    model_scope: str
    runtime_scope: str
    policy_root: str
    encoder_declaration: str
    head_bound_bytes: int
    read_bound_bytes: int
    body_ceiling_bytes: int
    body_cap_bytes: int
    send_chunk_bytes: int
    byte_ceiling: int
    default_result_count: int
    max_result_count: int
    supported_retrieval_modes: frozenset[str]
    supported_response_languages: frozenset[str]
    total_slots: int
    per_principal_slots: int
    address_capacity: int
    aggregate_read_cap: int

    def __repr__(self) -> str:
        return "OperatorInput(<redacted>)"


@dataclass(frozen=True, slots=True, repr=False)
class PreparedOperatorInput:
    """One exact admitted application configuration and its private inputs."""

    declaration: OperatorInput
    config: cfg.RaggedizedConfig
    listener: cfg.PrivateListenerConfig
    process: cfg.ServingProcessConfig
    roots: cfg.ServingStoreRootsConfig
    startup_end: float

    @property
    def store_root(self) -> str:
        return self.roots.snapshots

    def __repr__(self) -> str:
        return "PreparedOperatorInput(<redacted>)"


def _integer(token: str) -> int:
    if len(token.removeprefix("-")) > _MAX_INT_DIGITS:
        raise ValueError
    return int(token)


def _reject_number(_token: str) -> None:
    raise ValueError


def _unique_members(pairs: list[tuple[str, object]]) -> dict[str, object]:
    members = dict(pairs)
    if len(members) != len(pairs):
        raise ValueError
    return members


def _check_depth(text: str) -> None:
    # A declaration has one object level and one optional list level.
    depth = 0
    quoted = escaped = False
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
            if depth > 2:
                raise ValueError
        elif char in "]}":
            depth -= 1


def _check_text(value: object, max_chars: int) -> None:
    if type(value) is not str or not 1 <= len(value) <= max_chars:
        raise ValueError
    value.encode("utf-8", "strict")


def _validate(record: object) -> OperatorInput:
    if type(record) is not dict or record.keys() != _FIELDS:
        raise ValueError
    snapshot_id = record["expected_snapshot_id"]
    if type(snapshot_id) is not str or _SNAPSHOT_ID.fullmatch(snapshot_id) is None:
        raise ValueError
    for field in _PATH_FIELDS:
        cfg.ServingStoreRootsConfig._check_path(record[field])
    for field, max_chars in _TEXT_LIMITS.items():
        _check_text(record[field], max_chars)
    for field, (minimum, maximum) in _INT_RANGES.items():
        value = record[field]
        if type(value) is not int or not minimum <= value <= maximum:
            raise ValueError
    if record["default_result_count"] > record["max_result_count"]:
        raise ValueError
    for field, max_chars in _LIST_LIMITS.items():
        values = record[field]
        if type(values) is not list or not 1 <= len(values) <= _MAX_LIST_ITEMS:
            raise ValueError
        for value in values:
            _check_text(value, max_chars)
        unique = frozenset(values)
        if len(unique) != len(values):
            raise ValueError
        record[field] = unique
    return OperatorInput(**record)


def admit(raw: bytes) -> OperatorInput:
    """Admit one closed, strict UTF-8 record from approved bytes."""
    try:
        if type(raw) is not bytes or not 1 <= len(raw) <= _MAX_RAW_BYTES:
            raise ValueError
        text = raw.decode("utf-8")
        _check_depth(text)
        record = json.loads(
            text,
            object_pairs_hook=_unique_members,
            parse_int=_integer,
            parse_float=_reject_number,
            parse_constant=_reject_number,
        )
        return _validate(record)
    except ValueError:
        pass
    raise OperatorInputRefused() from None


def _startup_held(end: float) -> bool:
    return type(end) is float and math.isfinite(end) and time.monotonic() < end


def prepare(raw: bytes, config_path: str, *, startup_end: float) -> PreparedOperatorInput:
    """Prepare with the separate approved app path and caller's original end.

    Ordinary config accepts finite positive timings. Checked serving also
    requires the operation duration to fit the route and policy deadline
    ceiling before profile selection. The listener accept wait is independent.
    """
    declaration = admit(raw)
    try:
        cfg.ServingStoreRootsConfig._check_path(config_path)
        if not _startup_held(startup_end):
            raise OperatorInputRefused()
        config = cfg.load_config(config_path)
    except (ValueError, OSError, RecursionError):
        pass
    else:
        if (
            type(config) is cfg.RaggedizedConfig
            and type(config.serving_listener) is cfg.PrivateListenerConfig
            and type(config.serving_process) is cfg.ServingProcessConfig
            and type(config.serving_store_roots) is cfg.ServingStoreRootsConfig
            and config.serving_process.operation_duration_seconds <= _MAX_OPERATION_DURATION_SECONDS
            and select_profiles(
                config, declaration.rerank_profile, declaration.query_profile
            ).status == SELECTION_SELECTED
            and _startup_held(startup_end)
        ):
            return PreparedOperatorInput(
                declaration,
                config,
                config.serving_listener,
                config.serving_process,
                config.serving_store_roots,
                startup_end,
            )
    raise OperatorInputRefused() from None
