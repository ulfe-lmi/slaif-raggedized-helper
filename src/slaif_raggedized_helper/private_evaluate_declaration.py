"""Pure byte admission for the private named evaluation declaration.

This module is under construction and does not expose a product interface.

``admit`` accepts exactly one ``bytes`` object of length 1..65,536 and
returns one closed immutable :class:`NamedDeclaration` for one configured
named evaluation plan.  It performs no filesystem or clock work, no
encoder or snapshot setup, no authority proof, no live operation and no
CLI work.  The future command supplies one trusted existing config file
and separate raw plan and dataset files; this pure entry takes only the
exact declared bytes.  Every path in a passed declaration is a bounded
reference without a verified file or ownership claim, and a supplied
declaration cannot mint runtime authority.

Safety structure:

1. exact ``bytes`` type and the hard 1..65,536-byte envelope, checked
   inside the one fixed refusal boundary;
2. UTF-8 strict decode of the admitted bytes;
3. the existing pure quote-aware depth check
   (``qualification.parity_io._depth_check``, the 64-container envelope
   already used by specio) before decoding;
4. the standard strict JSON decoder with the exact pre-conversion
   bounded hooks: duplicate-decoded-key rejection, integer tokens of at
   most 16 digits before conversion, no float tokens and no nonstandard
   constants; plain JSON structural syntax, escape handling and
   one-document parsing belong to the decoder;
5. exact schema validation: the ten exact top-level keys, exact int
   schema 1, the existing ASCII identifier pattern for the plan, config
   and declaration IDs, split exactly tuning or held_out, the nine exact
   path keys each under the existing bounded absolute reference grammar
   (including the refusal of slash-only paths), the budget objects as
   exact field sets independent of serialization order holding exact
   ints 0 to the cap at the corresponding current dataclass field
   position, one ordered four-field expected encoder tuple, and a sorted
   unique tuple of up to 128 bare Gold digests;
6. the exact existing nominal :class:`source_cohort_runner.Config`,
   :class:`source_cohort_runner.Budget` and
   :class:`evaluation_program.GradeBudget` are constructed only after the
   complete strict field-set and type validation, always in the current
   dataclass field order with the matching cap positions.

The admitted byte length, the depth and the existing exact field
grammars bound the work.  Every ordinary refusal, including the
byte-envelope refusal, normalizes to :class:`DeclarationError` with the
exact fixed message ``private named evaluation declaration refused`` and
explicit context suppression: no raw payload, key, path, hash or
traceback context escapes and no partial result is returned.
``BaseException`` subclasses (``KeyboardInterrupt``, ``SystemExit`` and
the test sentinels) propagate unchanged.
"""

import json
from dataclasses import dataclass, fields

from .evaluation_program import (
    GradeBudget,
    _BARE_HASH,
    _HASH,
    _ID,
    _MAX_BUDGET as _GRADE_BUDGET_CAPS,
)
from .private_policy_capture import _root_path_ok
from .qualification.parity_io import _depth_check
from .source_cohort_runner import Budget, Config, _MAX_BUDGET as _SOURCE_BUDGET_CAPS

__all__ = ("DeclarationError", "NamedDeclaration", "admit")

_MESSAGE = "private named evaluation declaration refused"

_MAX_RAW = 65536
_MAX_INT_DIGITS = 16
_MAX_GOLD = 128
_ENCODER_FIELDS = 4

_SCHEMA = 1
_SPLIT = frozenset(("tuning", "held_out"))

_TOP_KEYS = frozenset((
    "schema", "plan_id", "split", "paths", "config_id", "declaration_id",
    "source_budget", "grade_budget", "encoder_identity", "gold_ids",
))
_PATH_KEYS = frozenset((
    "plan", "dataset", "originals", "derived", "snapshots",
    "policy", "supplied", "encoder", "reports",
))
_SOURCE_FIELDS = tuple(item.name for item in fields(Budget))
_GRADE_FIELDS = tuple(item.name for item in fields(GradeBudget))


class DeclarationError(ValueError):
    """Content-free refusal of the entire declaration admission."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_MESSAGE)


@dataclass(frozen=True, repr=False, slots=True)
class NamedDeclaration:
    """One closed immutable named evaluation declaration.

    ``repr=False`` keeps every path and value out of the record repr, and
    slots close the record's own field inventory.  ``config``,
    ``source_budget`` and ``grade_budget`` are the exact existing nominal
    types, constructed only after the complete admission validation; the
    budgets hold the admitted values against the existing caps, with the
    genuine runtime enforcing count-derived minimums and the exact
    plan/dataset/pin/authority later.
    """

    plan_id: str
    split: str
    plan: str
    dataset: str
    originals: str
    derived: str
    snapshots: str
    policy: str
    supplied: str
    encoder: str
    reports: str
    config: Config
    source_budget: Budget
    grade_budget: GradeBudget
    encoder_identity: tuple
    gold_ids: tuple


def _int_token(token):
    """Bound the exact integer token before conversion."""
    digits = token[1:] if token[:1] == "-" else token
    if len(digits) > _MAX_INT_DIGITS:
        raise ValueError
    return int(token)


def _float_token(token):
    """No float token belongs to the declared subset."""
    raise ValueError


def _constant_token(name):
    """No nonstandard constant belongs to the declared subset."""
    raise ValueError


def _object_pairs(pairs):
    """Build a JSON object while refusing duplicate decoded keys."""
    seen = set()
    result = {}
    for key, value in pairs:
        if key in seen:
            raise ValueError
        seen.add(key)
        result[key] = value
    return result


def _id(value):
    return type(value) is str and _ID.fullmatch(value) is not None


def _budget_fields(value, names, caps):
    """Validate one budget object as the exact nominal field set.

    The keys must be exactly the current dataclass field names as a set,
    independent of serialization order (a noncanonical field count or an
    unknown name refuses), and every value must be an exact int of 0 to
    the cap at the corresponding dataclass field position.
    """
    if type(value) is not dict:
        raise ValueError
    if frozenset(value) != frozenset(names):
        raise ValueError
    out = []
    for name, cap in zip(names, caps, strict=True):
        item = value[name]
        if type(item) is not int or not 0 <= item <= cap:
            raise ValueError
        out.append(item)
    return tuple(out)


def _encoder_identity(value):
    """Validate the one ordered four-field expected encoder tuple."""
    if type(value) is not list or len(value) != _ENCODER_FIELDS:
        raise ValueError
    out = []
    for index, item in enumerate(value):
        if type(item) is not str:
            raise ValueError
        pattern = _HASH if index == 1 else _BARE_HASH
        if pattern.fullmatch(item) is None:
            raise ValueError
        out.append(item)
    return tuple(out)


def _gold_ids(value):
    """Validate the sorted unique tuple of up to 128 bare Gold digests."""
    if type(value) is not list or not 0 <= len(value) <= _MAX_GOLD:
        raise ValueError
    previous = None
    for item in value:
        if type(item) is not str or _BARE_HASH.fullmatch(item) is None:
            raise ValueError
        if previous is not None and previous >= item:
            raise ValueError
        previous = item
    return tuple(value)


def _validate(root):
    """Apply the exact declaration schema and construct the nominal record.

    Every field-set and type gate holds before the exact existing nominal
    Config, Budget and GradeBudget are constructed, always in the current
    dataclass field order with the matching cap positions; the genuine
    runtime later enforces count-derived minimums and the exact
    plan/dataset/pin/authority, so no bound here is a runtime authority.
    """
    if type(root) is not dict or frozenset(root) != _TOP_KEYS:
        raise ValueError
    if type(root["schema"]) is not int or root["schema"] != _SCHEMA:
        raise ValueError
    plan_id = root["plan_id"]
    config_id = root["config_id"]
    declaration_id = root["declaration_id"]
    if not all(_id(v) for v in (plan_id, config_id, declaration_id)):
        raise ValueError
    split = root["split"]
    if type(split) is not str or split not in _SPLIT:
        raise ValueError
    paths = root["paths"]
    if type(paths) is not dict or frozenset(paths) != _PATH_KEYS:
        raise ValueError
    for key in _PATH_KEYS:
        if not _root_path_ok(paths[key]):
            raise ValueError
    source_values = _budget_fields(
        root["source_budget"], _SOURCE_FIELDS, _SOURCE_BUDGET_CAPS
    )
    grade_values = _budget_fields(
        root["grade_budget"], _GRADE_FIELDS, _GRADE_BUDGET_CAPS
    )
    encoder_identity = _encoder_identity(root["encoder_identity"])
    gold_ids = _gold_ids(root["gold_ids"])
    return NamedDeclaration(
        plan_id,
        split,
        paths["plan"],
        paths["dataset"],
        paths["originals"],
        paths["derived"],
        paths["snapshots"],
        paths["policy"],
        paths["supplied"],
        paths["encoder"],
        paths["reports"],
        Config(config_id, declaration_id),
        Budget(*source_values),
        GradeBudget(*grade_values),
        encoder_identity,
        gold_ids,
    )


def admit(raw):
    """Admit exact named evaluation declaration bytes.

    Pure byte admission: no filesystem or clock work, no encoder or
    snapshot setup, no authority proof, no live operation and no CLI.
    One consistent fixed ordinary refusal boundary with explicit context
    suppression covers the byte envelope, the decode, the depth, the
    decoder hooks, and the schema; ``BaseException`` subclasses
    propagate unchanged.
    """
    refused = False
    declaration = None
    try:
        if type(raw) is not bytes or not 1 <= len(raw) <= _MAX_RAW:
            raise ValueError
        text = raw.decode("utf-8")
        _depth_check(text)
        root = json.loads(
            text,
            object_pairs_hook=_object_pairs,
            parse_int=_int_token,
            parse_float=_float_token,
            parse_constant=_constant_token,
        )
        declaration = _validate(root)
    except Exception:
        refused = True
    if refused:
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as context; from
        # None keeps the suppression explicit for every ordinary
        # refusal, including the byte-envelope refusal.
        raise DeclarationError() from None
    return declaration
