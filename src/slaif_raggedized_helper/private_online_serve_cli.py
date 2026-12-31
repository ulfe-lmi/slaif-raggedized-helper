"""Offline inspection of one explicitly named and pinned serving plan."""

import json
from math import isfinite
from time import monotonic

_HELP = """usage: raggedized serve --check-plan --plan PATH --plan-sha256 HEX
       raggedized serve --check-candidate --plan PATH --plan-sha256 HEX
                        --snapshot-id sha256:HEX --generation N
       raggedized serve [-h | --help]

Inspect a pinned serving plan offline (plan only) or check a detached candidate.
Supply each check option once. PATH is absolute and HEX is lowercase SHA-256.
"""


def _plan_options(argv: list[str]) -> tuple[str, str] | None:
    if len(argv) != 5:
        return None

    options: dict[str, str] = {}
    remaining = iter(argv)
    for option in remaining:
        if option in options:
            return None
        if option == "--check-plan":
            options[option] = ""
        elif option in ("--plan", "--plan-sha256"):
            value = next(remaining, "")
            if not value or value.startswith("-"):
                return None
            options[option] = value
        else:
            return None

    if len(options) == 3:
        return options["--plan"], options["--plan-sha256"]
    return None


def _result(checked: bool) -> int:
    status = "plan_checked" if checked else "plan_check_failed"
    print(json.dumps({"schema": 1, "status": status, "scope": "plan_only"}, separators=(",", ":")))
    return 0 if checked else 2


def main(argv: list[str]) -> int:
    """Dispatch offline serving checks under their respective fixed ends."""
    if any(
        type(arg) is str and (arg == "--check-candidate" or arg.startswith("--check-candidate="))
        for arg in argv
    ):
        try:
            started = monotonic()
            if type(started) is not float or not isfinite(started):
                raise ValueError
            end = started + 30.0
            from .private_candidate_cli import main as candidate_main
        except Exception:
            print('{"schema":1,"scope":"candidate_only","status":"candidate_check_failed"}')
            return 2
        return candidate_main(argv, end=end)
    try:
        end = monotonic() + 5.0
        if argv in (["-h"], ["--help"]):
            print(_HELP, end="")
            return 0

        options = _plan_options(argv)
        if options is None or not isfinite(end):
            return _result(False)

        from .private_online_serving_plan import ApprovedServingPlan, read_approved_serving_plan

        if not monotonic() < end:
            return _result(False)
        plan = read_approved_serving_plan(*options, end)
        checked = monotonic() < end and type(plan) is ApprovedServingPlan
    except Exception:
        checked = False
    return _result(checked)
