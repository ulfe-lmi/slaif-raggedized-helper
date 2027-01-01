"""Private module behavior with synthetic plan inputs and bounded fault tests."""

import asyncio
import builtins
import subprocess
import sys
import warnings
from concurrent.futures import CancelledError
from itertools import permutations
from pathlib import Path

import pytest
from test_private_rerank_plan_inspection import inputs as inputs
from test_private_rerank_plan_inspection import synthetic_cpython312 as synthetic_cpython312

from slaif_raggedized_helper import private_rerank_cli as cli
from slaif_raggedized_helper import private_rerank_plan as plan

MODULE = "slaif_raggedized_helper.private_rerank_cli"
PATH = "/synthetic non-authoritative plan.json"
PIN = "a" * 64
CHECKED = '{"schema":1,"scope":"inputs_only","status":"inputs_checked"}\n'
UNAVAILABLE = '{"schema":1,"scope":"inputs_only","status":"inputs_unavailable"}\n'
USAGE = f"usage: python -m {MODULE} --check-plan --plan PATH --plan-sha256 HEX\n"


def _options(path=PATH, pin=PIN):
    return ["--check-plan", "--plan", str(path), "--plan-sha256", pin]


@pytest.mark.parametrize("flag", ["-h", "--help"])
def test_module_help(flag):
    completed = subprocess.run(
        [sys.executable, "-B", "-m", MODULE, flag], capture_output=True, timeout=15,
    )
    assert (completed.returncode, completed.stdout, completed.stderr) == (0, USAGE.encode(), b"")


def test_module_refuses_missing_plan_privately(tmp_path):
    path = tmp_path / "synthetic non-authoritative plan.json"
    completed = subprocess.run(
        [sys.executable, "-B", "-W", "always", "-m", MODULE, *_options(path)],
        capture_output=True, timeout=15,
    )
    assert (completed.returncode, completed.stdout, completed.stderr) == (
        2, UNAVAILABLE.encode(), b"",
    )


def test_real_synthetic_plan_and_changed_pin(inputs, synthetic_cpython312, capsys):
    args = _options(inputs.path, inputs.write())
    assert cli.main(args) == 0
    assert capsys.readouterr() == (CHECKED, "")
    assert not Path(inputs.fields["private_socket_root"]).exists()
    inputs.path.write_bytes(inputs.path.read_bytes() + b"\n")
    assert cli.main(args) == 2
    assert capsys.readouterr() == (UNAVAILABLE, "")


@pytest.mark.parametrize(
    "ordered", list(permutations((("--check-plan",), ("--plan", PATH), ("--plan-sha256", PIN)))),
    ids=("check-plan-pin", "check-pin-plan", "plan-check-pin", "plan-pin-check",
         "pin-check-plan", "pin-plan-check"),
)
def test_exact_options_accept_each_order(ordered, monkeypatch, capsys):
    def inspect(path, *, plan_sha256, end):
        assert (path, plan_sha256, end) == (PATH, PIN, 15.0)
        return plan.RerankPlanInspection.INPUTS_CHECKED

    monkeypatch.setattr(cli, "monotonic", lambda: 10.0)
    monkeypatch.setattr(plan, "inspect_private_rerank_plan", inspect)
    assert cli.main([arg for option in ordered for arg in option]) == 0
    assert capsys.readouterr() == (CHECKED, "")


@pytest.mark.parametrize(
    "args",
    [
        pytest.param([], id="empty"),
        pytest.param(_options()[1:], id="missing-check"),
        pytest.param(_options()[:-1], id="missing-pin-value"),
        pytest.param(_options()[:1] + _options()[3:], id="missing-plan"),
        pytest.param(_options("relative.json"), id="relative-path"),
        pytest.param(_options(pin="A" * 64), id="uppercase-pin"),
        pytest.param(_options(pin="g" + PIN[1:]), id="nonhex-pin"),
        pytest.param(_options(pin=PIN[:-1]), id="short-pin"),
        pytest.param(_options(pin=PIN + "\n"), id="pin-newline"),
        pytest.param(["--check-plan", f"--plan={PATH}", "--plan-sha256", PIN], id="joined-value"),
        pytest.param(["--check-pl", *_options()[1:]], id="abbreviated"),
        pytest.param(["--check-plan", "--plan", "--check-plan", "--plan-sha256", PIN],
                     id="option-as-plan"),
        pytest.param(["--plan", "--check-plan", PATH, "--plan-sha256", PIN],
                     id="check-between-option-and-value"),
        pytest.param(["--check-plan", "--plan", PATH, "--plan", PATH], id="duplicate-plan"),
        pytest.param(_options() + ["--check-plan"], id="duplicate-check"),
        pytest.param(_options() + ["--plan-sha256", PIN], id="duplicate-pin"),
        pytest.param(_options() + ["--"], id="terminator"),
        pytest.param(_options() + ["synthetic extra"], id="extra-positional"),
        pytest.param(_options() + ["--help"], id="combined-help"),
        pytest.param(["-h", "--help"], id="multiple-help"),
    ],
)
def test_malformed_options_refuse_before_inspection(args, monkeypatch, capsys):
    def unexpected(*args, **kwargs):
        pytest.fail("malformed options reached the inspection")

    monkeypatch.setattr(plan, "inspect_private_rerank_plan", unexpected)
    assert cli.main(args) == 2
    assert capsys.readouterr() == (UNAVAILABLE, "")


@pytest.mark.parametrize("boundary", ["import", "inspection"])
def test_deadline_includes_import_and_inspection(boundary, monkeypatch, capsys):
    now = 20.0
    imported = False
    inspected = False
    original_import = builtins.__import__

    def observe_import(name, globals=None, locals=None, fromlist=(), level=0):
        nonlocal imported, now
        module = original_import(name, globals, locals, fromlist, level)
        if name == "private_rerank_plan" and level == 1:
            imported = True
            if boundary == "import":
                now = 25.0
        return module

    def inspect(path, *, plan_sha256, end):
        nonlocal inspected, now
        assert imported
        assert (path, plan_sha256, end) == (PATH, PIN, 25.0)
        inspected = True
        now = end
        return plan.RerankPlanInspection.INPUTS_CHECKED

    monkeypatch.setattr(cli, "monotonic", lambda: now)
    monkeypatch.setattr(plan, "inspect_private_rerank_plan", inspect)
    monkeypatch.setattr(builtins, "__import__", observe_import)
    assert cli.main(_options()) == 2
    assert imported
    assert inspected == (boundary == "inspection")
    assert capsys.readouterr() == (UNAVAILABLE, "")


@pytest.mark.parametrize(
    "outcome",
    [
        pytest.param(plan.RerankPlanInspection.INPUTS_UNAVAILABLE, id="unavailable-enum"),
        pytest.param("inputs checked", id="equal-string"),
        pytest.param(True, id="truthy-return"),
        pytest.param(OSError("synthetic non-authoritative marker"), id="ordinary-error"),
    ],
)
def test_other_outcomes_and_warnings_refuse_privately(outcome, monkeypatch, capsys):
    def inspect(*args, **kwargs):
        warnings.warn("synthetic non-authoritative marker", stacklevel=2)
        if isinstance(outcome, OSError):
            raise outcome
        return outcome

    monkeypatch.setattr(plan, "inspect_private_rerank_plan", inspect)
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        assert cli.main(_options()) == 2
    assert not captured
    assert capsys.readouterr() == (UNAVAILABLE, "")


@pytest.mark.parametrize(
    "error_type", [InterruptedError, CancelledError, asyncio.CancelledError, KeyboardInterrupt],
)
def test_interruption_preserves_identity(error_type, monkeypatch, capsys):
    original = error_type("synthetic non-authoritative marker")

    def inspect(*args, **kwargs):
        raise original

    monkeypatch.setattr(plan, "inspect_private_rerank_plan", inspect)
    with pytest.raises(error_type) as caught:
        cli.main(_options())
    assert caught.value is original
    assert capsys.readouterr() == ("", "")
