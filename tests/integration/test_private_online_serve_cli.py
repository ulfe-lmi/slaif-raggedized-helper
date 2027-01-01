"""Public CLI dispatch over disposable synthetic serving plans."""

import builtins
import io
import os
import signal
import socket
import subprocess
from time import monotonic

import pytest

from slaif_raggedized_helper import cli
from slaif_raggedized_helper import private_online_serve_cli as serve_cli
from slaif_raggedized_helper import private_online_serving_plan as serving_plan
from test_private_evaluate_input_file import _assert_serving_release, _observe_serving_read
from test_private_online_serving_plan import _wire, _write
from test_private_online_serving_plan import plan_input as plan_input

_CHECKED = '{"schema":1,"status":"plan_checked","scope":"plan_only"}\n'
_FAILED = '{"schema":1,"status":"plan_check_failed","scope":"plan_only"}\n'
_MARKER = "synthetic-non-authoritative-marker"


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unrelated operation")


def _guard_imports(patch, *excluded):
    original = builtins.__import__

    def guarded(name, globals=None, locals=None, fromlist=(), level=0):
        modules = (name.rsplit(".", 1)[-1], *(fromlist or ()))
        for module in modules:
            if module in excluded or (
                module.startswith("private_online_serving_")
                and module != "private_online_serving_plan"
            ):
                _unexpected()
        return original(name, globals, locals, fromlist, level)

    patch.setattr(builtins, "__import__", guarded)


def _guard_runtime(patch):
    patch.setattr(cli, "load_config", _unexpected)
    patch.setattr(signal, "signal", _unexpected)
    patch.setattr(socket, "socket", _unexpected)
    patch.setattr(subprocess, "Popen", _unexpected)


def _guard_files(patch):
    patch.setattr(builtins, "open", _unexpected)
    patch.setattr(io, "open", _unexpected)
    patch.setattr(os, "open", _unexpected)


def _arguments(path, digest):
    return ["serve", "--check-plan", "--plan", str(path), "--plan-sha256", digest]


def test_top_level_help_lists_offline_inspection_without_loading_command(monkeypatch, capsys):
    with monkeypatch.context() as patch:
        _guard_imports(patch, "private_online_serve_cli", "private_online_serving_plan")
        _guard_runtime(patch)
        with pytest.raises(SystemExit) as exc:
            cli.main(["--help"])
    assert exc.value.code == 0
    out, err = capsys.readouterr()
    assert "inspect a pinned serving plan offline (plan only)" in out
    assert err == ""


def test_top_level_parity_help_still_delegates_without_loading_serve(monkeypatch, capsys):
    with monkeypatch.context() as patch:
        _guard_imports(patch, "private_online_serve_cli", "private_online_serving_plan")
        _guard_runtime(patch)
        with pytest.raises(SystemExit) as exc:
            cli.main(["parity", "--help"])
    assert exc.value.code == 0
    out, err = capsys.readouterr()
    assert "embedding" in out and "rerank" in out
    assert err == ""


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_command_help_has_exact_grammar_and_no_reader(monkeypatch, capsys, flag):
    with monkeypatch.context() as patch:
        _guard_imports(patch, "private_online_serving_plan")
        _guard_runtime(patch)
        _guard_files(patch)
        assert cli.main(["serve", flag]) == 0
    out, err = capsys.readouterr()
    assert "raggedized serve --check-plan --plan PATH --plan-sha256 HEX" in out
    assert "plan only" in out
    assert err == ""


@pytest.mark.parametrize("reordered", [False, True])
def test_check_reads_one_exact_plan_with_absent_references(
    plan_input, monkeypatch, capsys, reordered
):
    path, row = plan_input
    raw = _wire(row)
    digest = _write(path, raw)
    assert list(path.parent.iterdir()) == [path]

    start = monotonic()
    ticks = iter((start, start + 1.0, start + 2.0))
    real_reader = serving_plan.read_approved_serving_plan
    calls = []

    def observe(path_arg, digest_arg, end):
        calls.append((path_arg, digest_arg, end))
        return real_reader(path_arg, digest_arg, end)

    argv = _arguments(path, digest)
    if reordered:
        argv = ["serve", "--plan-sha256", digest, "--plan", str(path), "--check-plan"]
    with monkeypatch.context() as patch:
        _guard_imports(patch)
        _guard_runtime(patch)
        patch.setattr(serve_cli, "monotonic", lambda: next(ticks))
        patch.setattr(serving_plan, "read_approved_serving_plan", observe)
        observed = _observe_serving_read(patch)
        assert cli.main(argv) == 0

    assert calls == [(str(path), digest, start + 5.0)]
    _assert_serving_release(observed, calls[0][2], leaf_opens=1)
    assert observed.reads == [(len(raw), len(raw)), (1, 0)]
    assert list(path.parent.iterdir()) == [path]
    assert capsys.readouterr() == (_CHECKED, "")


@pytest.mark.parametrize(
    "tail",
    [
        [],
        ["--check-plan"],
        ["--plan", "/" + _MARKER, "--plan-sha256", "a" * 64],
        ["--check-plan", "--pl", "/" + _MARKER, "--plan-sha256", "a" * 64],
        ["--check-plan", "--plan", "/" + _MARKER, "--plan-sha", "a" * 64],
        ["--check-plan", "--plan", "--plan", "--plan-sha256", "a" * 64],
        ["--check-plan", "--plan", "", "--plan-sha256", "a" * 64],
        ["--check-plan", "--plan", "--help", "--plan-sha256", "a" * 64],
        ["--check-plan", "--plan", "/" + _MARKER, "--plan-sha256", ""],
        ["--check-plan", "--plan", "/" + _MARKER, "--plan", "a" * 64],
        ["--check-plan", "--plan-sha256", "a" * 64, "--plan-sha256", "b" * 64],
        ["--check-plan", "--check-plan", "--plan", "/" + _MARKER, "--plan-sha256", "a" * 64],
        ["--plan", "--check-plan", "/" + _MARKER, "--plan-sha256", "a" * 64],
        ["--check-plan", "--plan=/" + _MARKER, "--plan-sha256", "a" * 64],
        ["--check-plan", "--plan", "/" + _MARKER, "--plan-sha256=" + "a" * 64],
        ["--check-plan", "--plan", "/" + _MARKER, "--", "a" * 64],
        ["--check-plan", "--plan", "/" + _MARKER, "--plan-sha256", "a" * 64, "--help"],
        ["--check-plan", "--plan", "/" + _MARKER, "--plan-sha256", "a" * 64, "--verbose"],
        ["--help", _MARKER],
    ],
)
def test_invalid_arguments_have_fixed_refusal_and_no_file_work(monkeypatch, capsys, tail):
    monkeypatch.setenv("RAGGEDIZED_PLAN", "/" + _MARKER)
    monkeypatch.setenv("RAGGEDIZED_PLAN_SHA256", "a" * 64)
    with monkeypatch.context() as patch:
        _guard_imports(patch, "private_online_serving_plan")
        _guard_runtime(patch)
        _guard_files(patch)
        assert cli.main(["serve", *tail]) == 2
    assert capsys.readouterr() == (_FAILED, "")


def test_invalid_pin_syntax_refuses_before_file_work(monkeypatch, capsys):
    with monkeypatch.context() as patch:
        _guard_imports(patch)
        _guard_runtime(patch)
        _guard_files(patch)
        assert cli.main(_arguments("/" + _MARKER, _MARKER)) == 2
    assert capsys.readouterr() == (_FAILED, "")


@pytest.mark.parametrize("case", ["wrong-pin", "malformed-plan", "missing-file"])
def test_real_reader_refusals_have_the_same_fixed_output(plan_input, monkeypatch, capsys, case):
    path, row = plan_input
    if case == "malformed-plan":
        digest = _write(path, ('{"' + _MARKER + '":').encode())
    elif case == "wrong-pin":
        actual = _write(path, _wire(row))
        digest = ("1" if actual[0] == "0" else "0") + actual[1:]
        monkeypatch.setattr(serving_plan, "_decode", _unexpected)
    else:
        digest = "a" * 64
    before = list(path.parent.iterdir())

    with monkeypatch.context() as patch:
        _guard_imports(patch)
        _guard_runtime(patch)
        assert cli.main(_arguments(path, digest)) == 2

    assert list(path.parent.iterdir()) == before
    assert capsys.readouterr() == (_FAILED, "")


@pytest.mark.parametrize(
    "ticks",
    [(None,), (float("nan"),), (float("inf"),), (100.0, 105.0), (100.0, 106.0)],
    ids=["missing", "nan", "infinite", "at-end", "past-end"],
)
def test_unusable_entry_end_refuses_without_reading(monkeypatch, capsys, ticks):
    clock = iter(ticks)
    with monkeypatch.context() as patch:
        _guard_runtime(patch)
        _guard_files(patch)
        patch.setattr(serve_cli, "monotonic", lambda: next(clock))
        patch.setattr(serving_plan, "read_approved_serving_plan", _unexpected)
        assert cli.main(_arguments("/" + _MARKER, "a" * 64)) == 2
    assert capsys.readouterr() == (_FAILED, "")


def test_plan_returned_at_the_original_end_cannot_report_success(plan_input, monkeypatch, capsys):
    path, row = plan_input
    digest = _write(path, _wire(row))
    start = monotonic()
    clock = iter((start, start + 1.0, start + 5.0))
    real_reader = serving_plan.read_approved_serving_plan
    calls = []

    def observe(path_arg, digest_arg, end):
        calls.append((path_arg, digest_arg, end))
        plan = real_reader(path_arg, digest_arg, end)
        assert type(plan) is serving_plan.ApprovedServingPlan
        return plan

    monkeypatch.setattr(serve_cli, "monotonic", lambda: next(clock))
    monkeypatch.setattr(serving_plan, "read_approved_serving_plan", observe)
    assert cli.main(_arguments(path, digest)) == 2
    assert calls == [(str(path), digest, start + 5.0)]
    assert capsys.readouterr() == (_FAILED, "")


@pytest.mark.parametrize("fault", [OSError, KeyboardInterrupt, SystemExit])
def test_reader_fault_keeps_fixed_refusal_or_original_interruption(
    monkeypatch, capsys, fault
):
    error = fault(_MARKER)

    def interrupted(*args):
        raise error

    monkeypatch.setattr(serving_plan, "read_approved_serving_plan", interrupted)
    if fault is OSError:
        assert cli.main(_arguments("/" + _MARKER, "a" * 64)) == 2
        assert capsys.readouterr() == (_FAILED, "")
    else:
        with pytest.raises(fault) as caught:
            cli.main(_arguments("/" + _MARKER, "a" * 64))
        assert caught.value is error
        assert capsys.readouterr() == ("", "")
