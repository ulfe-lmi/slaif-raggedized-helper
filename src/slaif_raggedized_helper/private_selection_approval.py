"""Read a pinned private approval for one offline snapshot transition.

The trusted operator holds the immutable input set and exclusive offline
custody. Lexical approval binds references. Reader rights, current policy,
and authority to change a selection require separate checks.
"""

from dataclasses import dataclass, fields
from hashlib import sha256
import json
from time import monotonic

from . import private_evaluate_input_file as checked_file
from .config import ServingStoreRootsConfig
from .private_online_serving_operator_input import (
    _MAX_GENERATION,
    _check_depth,
    _integer,
    _reject_number,
    _unique_members,
)
from .private_online_serving_plan import _valid_pin
from .raw_snapshot_selection import _encode_enriched

__all__ = ("SelectionApproval", "read_selection_approval")

_MAX_BYTES = 64 * 1024


@dataclass(frozen=True, slots=True, repr=False)
class SelectionApproval:
    """One exact offline action and its private references."""

    schema: int
    action: str
    candidate_snapshot_id: str
    expected_generation: int
    previous_snapshot_id: str | None
    plan_path: str
    plan_sha256: str
    snapshot_root: str
    policy_root: str
    policy_generation: int
    policy_wire_sha256: str
    exclusive_offline: bool

    def __repr__(self) -> str:
        return "SelectionApproval(<redacted>)"

    @property
    def expected_pointer_bytes(self) -> bytes | None:
        """Return the canonical previous enriched pointer for comparison."""
        if self.previous_snapshot_id is None:
            return None
        return _encode_enriched(self.expected_generation - 1, self.previous_snapshot_id)


_FIELDS = frozenset(field.name for field in fields(SelectionApproval))


def _valid_snapshot(value: object) -> bool:
    return type(value) is str and value.startswith("sha256:") and _valid_pin(value[7:])


def _decode(raw: bytes) -> SelectionApproval:
    text = record = None
    try:
        text = raw.decode("utf-8", "strict")
        _check_depth(text)
        record = json.loads(
            text, object_pairs_hook=_unique_members, parse_int=_integer,
            parse_float=_reject_number, parse_constant=_reject_number,
        )
        if type(record) is not dict or record.keys() != _FIELDS:
            raise ValueError
        schema, action = record["schema"], record["action"]
        generation = record["expected_generation"]
        policy_generation = record["policy_generation"]
        candidate, previous = record["candidate_snapshot_id"], record["previous_snapshot_id"]
        if (
            type(schema) is not int or schema != 1
            or type(action) is not str or action not in ("activate", "rollback")
            or record["exclusive_offline"] is not True
            or type(generation) is not int or not 1 <= generation <= _MAX_GENERATION
            or type(policy_generation) is not int or not 1 <= policy_generation <= _MAX_GENERATION
            or not _valid_snapshot(candidate)
            or not _valid_pin(record["plan_sha256"]) or not _valid_pin(record["policy_wire_sha256"])
        ):
            raise ValueError
        if generation == 1:
            if previous is not None or action != "activate":
                raise ValueError
        elif not _valid_snapshot(previous) or previous == candidate:
            raise ValueError
        paths = (record["plan_path"], record["snapshot_root"], record["policy_root"])
        for path in paths:
            ServingStoreRootsConfig._check_path(path)
        if len(set(paths)) != len(paths):
            raise ValueError
        return SelectionApproval(**record)
    finally:
        raw = text = record = None


def read_selection_approval(
    path: str, expected_sha256: str, end: float,
) -> SelectionApproval | None:
    """Check one private file within the original end and return lexical references.

    Ordinary faults return None. Interruptions retain their identity. The
    approval supplies no access to the named plan, stores, or policy.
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
