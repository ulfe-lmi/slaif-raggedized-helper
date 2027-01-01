"""One read-only detached serving candidate check with retained cleanup custody."""

import json
from math import isfinite
import re
from time import monotonic

from .private_online_serving_stores import ExistingStorePair, _StorePairCustody, _first_fault
from .private_policy_capture import _root_path_ok

_ACTION = "--check-candidate"
_VALUES = frozenset({"--plan", "--plan-sha256", "--snapshot-id", "--generation"})
_DIGEST = re.compile(r"[0-9a-f]{64}")
_GENERATION = re.compile(r"[1-9][0-9]{0,18}")
_MAX_GENERATION = 2**63 - 1
_CUSTODY = _StorePairCustody()
_STATUSES = {
    0: "candidate_fits",
    2: "candidate_check_failed",
    3: "cleanup_unconfirmed",
}


def _options(argv):
    if len(argv) != 9 or any(type(arg) is not str for arg in argv):
        return None
    options = {}
    remaining = iter(argv)
    for option in remaining:
        if option in options:
            return None
        if option == _ACTION:
            options[option] = None
        elif option in _VALUES:
            options[option] = next(remaining, "")
        else:
            return None
    if options.keys() != _VALUES | {_ACTION}:
        return None
    path = options["--plan"]
    pin = options["--plan-sha256"]
    snapshot = options["--snapshot-id"]
    generation = options["--generation"]
    if (
        not _root_path_ok(path)
        or len(pin) != 64 or _DIGEST.fullmatch(pin) is None
        or len(snapshot) != 71 or not snapshot.startswith("sha256:")
        or _DIGEST.fullmatch(snapshot[7:]) is None
        or not 1 <= len(generation) <= 19 or _GENERATION.fullmatch(generation) is None
    ):
        return None
    value = int(generation)
    if value > _MAX_GENERATION:
        return None
    return path, pin, snapshot, value


def retry_candidate_cleanup() -> None:
    """Retry the retained pair's release once after the operation is quiescent."""
    _CUSTODY.retry_release()


def _check(options, end):
    custody = _CUSTODY
    try:
        custody.reserve()
    except Exception:
        return 3 if custody.pair is not None else 2

    checked = clean = False
    pair = fault = settlement_fault = None
    try:
        from .private_online_serving_candidate import check_serving_candidate

        if monotonic() < end:
            path, pin, snapshot, generation = options
            pair = ExistingStorePair(end)
            custody.attach(pair)
            checked = check_serving_candidate(
                path, pin, candidate_snapshot_id=snapshot, expected_generation=generation,
                pair=pair,
            ) is True and pair.end is end and custody.pair is pair
    except BaseException as exc:
        fault = exc
    finally:
        try:
            clean = custody._settle() is True
        except BaseException as exc:
            settlement_fault = exc

    failure = _first_fault(fault, settlement_fault)
    if failure is not None and not isinstance(failure, Exception):
        raise failure
    if settlement_fault is not None or (pair is not None and not clean):
        return 3
    return 0 if clean and checked and failure is None and monotonic() < end else 2


def main(argv: list[str], *, end: float) -> int:
    """Print a candidate-only status after confirmation under the original end."""
    try:
        options = _options(argv)
        now = monotonic()
        valid_end = type(end) is float and isfinite(end) and 0 < end - now <= 30.0
        code = _check(options, end) if options is not None and valid_end else 2
        if code == 0 and not monotonic() < end:
            code = 2
    except Exception:
        code = 2
    print(json.dumps(
        {"schema": 1, "scope": "candidate_only", "status": _STATUSES[code]},
        sort_keys=True, ensure_ascii=True, separators=(",", ":"),
    ))
    return code
