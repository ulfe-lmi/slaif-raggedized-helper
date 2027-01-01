"""Offline plan inspection and explicitly supervised serving runs."""

from __future__ import annotations

from dataclasses import dataclass

import json
from math import isfinite
from threading import current_thread, main_thread
from time import monotonic
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .private_online_page_inventory import PageInventory
    from .private_online_serving_plan_counts import (
        EvidenceCountRole,
        GatewayCountRole,
        ServingPlanCountApproval,
    )
    from .private_online_serving_plan_run import ServingPlanRunOwner

_HELP = """usage: raggedized serve --check-plan --plan PATH --plan-sha256 HEX
       raggedized serve --check-epochs --plan PATH --plan-sha256 HEX
       raggedized serve --run-plan --plan PATH --plan-sha256 HEX
       raggedized serve --check-candidate --plan PATH --plan-sha256 HEX
                        --snapshot-id sha256:HEX --generation N
       raggedized serve [-h | --help]

Inspect a pinned serving plan offline (plan only).
Check a detached serving candidate offline.
Compare policy epochs offline using trusted operator-approved inputs.
Epoch agreement does not establish readiness or grant permission.
Run only under a trusted supervisor with an approved in-memory launch context.
Supply each option once. PATH is absolute and HEX is lowercase SHA-256.
"""


@dataclass(frozen=True, slots=True, repr=False)
class ServingLaunchContext:
    """Independent approvals and caller-retained resources for one checked run.

    The supervisor owns the exact owner through return or interruption and
    reconciles pending release only after unwind and quiescence. It separately
    retains any prewarm owner and confirms listener retirement.
    """

    owner: ServingPlanRunOwner
    path: str
    expected_sha256: str
    startup_end: float
    approval: ServingPlanCountApproval
    evidence: EvidenceCountRole
    gateway: GatewayCountRole
    page_inventory: PageInventory | None = None


def _plan_options(argv: list[str], action: str) -> tuple[str, str] | None:
    if len(argv) != 5 or any(type(arg) is not str for arg in argv):
        return None

    options: dict[str, str] = {}
    remaining = iter(argv)
    for option in remaining:
        if option in options:
            return None
        if option == action:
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


def _epochs_match(path: str, pin: str, end: float) -> bool:
    from .private_evaluate_input_file import read_serving_declaration
    from .private_online_serving_gateway_current_file import read_approved_serving_gateway_current
    from .private_online_serving_operator_input import admit
    from .private_online_serving_plan import read_approved_serving_plan
    from .private_online_serving_policy_observation import (
        _budget,
        _startup_policy_selection_matches,
    )
    from .private_online_serving_rerank_current_file import read_approved_serving_rerank_current
    from .private_policy_capture import PolicyCaptureReader

    if not monotonic() < end:
        return False
    plan = read_approved_serving_plan(path, pin, end)
    if plan is None or not monotonic() < end:
        return False
    declaration = admit(read_serving_declaration(plan.declaration_path, end))
    reader = PolicyCaptureReader(declaration.policy_root)
    budget = _budget(end)
    if budget is None:
        return False
    selected = reader.read_selection(deadline_ms=budget)
    if not monotonic() < end:
        return False
    gateway = read_approved_serving_gateway_current(
        plan.gateway_current.path, plan.gateway_current.sha256, end,
    )
    if gateway is None or not monotonic() < end:
        return False
    rerank = read_approved_serving_rerank_current(
        plan.rerank_current.path, plan.rerank_current.sha256, end,
    )
    return (
        rerank is not None
        and rerank.worker is not None
        and gateway.observation.policy_epoch == rerank.worker.epoch == selected.generation
        and monotonic() < end
        and _startup_policy_selection_matches(reader, selected, end)
        and monotonic() < end
    )


def _check_epochs(argv: list[str]) -> int:
    try:
        end = monotonic() + 5.0
        options = _plan_options(argv, "--check-epochs")
        matched = options is not None and isfinite(end) and _epochs_match(*options, end)
    except Exception:
        matched = False
    status = "epochs_match" if matched else "epochs_check_failed"
    result = {"schema": 1, "status": status, "scope": "policy_epochs"}
    print(json.dumps(result, separators=(",", ":")))
    return 0 if matched else 2


def _run_result(status: str, code: int) -> int:
    print(json.dumps({"schema": 1, "status": status, "scope": "plan_run"}, separators=(",", ":")))
    return code


def _run_refused() -> int:
    return _run_result("refused", 2)


def _run_plan(argv: list[str], context: ServingLaunchContext | None) -> int:
    try:
        options = _plan_options(argv, "--run-plan")
        if (
            options is None
            or type(context) is not ServingLaunchContext
            or current_thread() is not main_thread()
            or type(context.path) is not str
            or type(context.expected_sha256) is not str
            or options != (context.path, context.expected_sha256)
            or type(context.startup_end) is not float
            or not isfinite(context.startup_end)
            or not 0.0 < context.startup_end - monotonic() <= 30.0
        ):
            return _run_refused()

        from .private_online_serving_plan_counts import run_serving_plan_with_approved_counts
        from .private_online_serving_supply_lifetime import ServingSupplyLifetimeOutcome
    except Exception:
        return _run_refused()

    try:
        outcome = run_serving_plan_with_approved_counts(
            context.owner,
            context.path,
            context.expected_sha256,
            startup_end=context.startup_end,
            approval=context.approval,
            evidence=context.evidence,
            gateway=context.gateway,
            page_inventory=context.page_inventory,
        )
    except Exception:
        return _run_result("cleanup_unconfirmed", 3)
    if outcome is ServingSupplyLifetimeOutcome.CLEAN_STOP:
        return _run_result("clean_stop", 0)
    if outcome is ServingSupplyLifetimeOutcome.REFUSED:
        return _run_refused()
    return _run_result("cleanup_unconfirmed", 3)


def main(argv: list[str], *, serve_context: ServingLaunchContext | None = None) -> int:
    """Inspect offline or run with explicit trusted bindings.

    Run exit 0 reports the exact clean-stop outcome, exit 2 reports refusal,
    and exit 3 leaves cleanup unconfirmed. Refusal alone does not confirm
    cleanup of a prior attempt. Interruptions propagate to the supervisor.
    This entry never retries or reconciles ownership.
    """
    if argv in (["-h"], ["--help"]):
        print(_HELP, end="")
        return 0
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
    if "--run-plan" in argv:
        return _run_plan(argv, serve_context)
    if "--check-epochs" in argv and "--check-plan" not in argv:
        return _check_epochs(argv)
    try:
        end = monotonic() + 5.0
        options = _plan_options(argv, "--check-plan")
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
