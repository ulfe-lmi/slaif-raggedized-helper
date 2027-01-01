"""Supervised CLI admission with offline, test-owned launch boundaries."""

import builtins
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError, replace
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import cli
from slaif_raggedized_helper import private_online_serve_cli as serve_cli
from slaif_raggedized_helper import private_online_serving_plan_counts as counts
from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    GatewayTextCounterWithEnd,
)
from slaif_raggedized_helper.private_online_serving_supply_lifetime import (
    ServingSupplyLifetimeOutcome as Outcome,
)
from test_private_online_serve_cli import _guard_files, _guard_imports, _guard_runtime
from test_private_online_serving_plan import _wire, _write
from test_private_online_serving_plan import plan_input as plan_input


def _dormant(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unexpected operation")


@pytest.fixture
def context():
    approval = counts.ServingPlanCountApproval(
        plan_sha256="a" * 64,
        route_identity="synthetic-route",
        runtime_scope="synthetic-runtime",
        tokenizer_artifact_sha256="b" * 64,
        preprocessing_identity="synthetic-preprocessing",
        grouped_excerpt_policy="synthetic-excerpt-policy",
        gateway_tokenizer_policy="synthetic-wire-policy",
        template_build_id="synthetic-template",
        context_capacity=4096,
        payload_cap_bytes=16384,
    )
    evidence = counts.EvidenceCountRole(
        tokenizer_artifact_sha256=approval.tokenizer_artifact_sha256,
        preprocessing_identity=approval.preprocessing_identity,
        grouped_excerpt_policy=approval.grouped_excerpt_policy,
        counter=EvidenceSequenceCounterWithEnd(_dormant),
    )
    gateway = counts.GatewayCountRole(
        tokenizer_artifact_sha256=approval.tokenizer_artifact_sha256,
        preprocessing_identity=approval.preprocessing_identity,
        declaration=GatewayTextCountDeclaration(
            route_identity=approval.route_identity,
            runtime_scope=approval.runtime_scope,
            tokenizer_policy=approval.gateway_tokenizer_policy,
            template_build_id=approval.template_build_id,
            context_capacity=approval.context_capacity,
            payload_cap_bytes=approval.payload_cap_bytes,
            count_bytes=GatewayTextCounterWithEnd(_dormant),
        ),
    )
    return serve_cli.ServingLaunchContext(
        owner=plan_run.ServingPlanRunOwner(),
        path="/synthetic/approved-plan",
        expected_sha256=approval.plan_sha256,
        startup_end=monotonic() + 10,
        approval=approval,
        evidence=evidence,
        gateway=gateway,
    )


def _args(context):
    return ["serve", "--run-plan", "--plan", context.path, "--plan-sha256", context.expected_sha256]


def _result(capsys, status):
    out, err = capsys.readouterr()
    assert json.loads(out) == {"schema": 1, "status": status, "scope": "plan_run"}
    assert err == ""


@pytest.mark.parametrize("variant", ["mixed", "duplicate", "missing", "equals", "abbrev", "extra"])
def test_run_grammar_refuses_before_import_or_file_work(variant, context, monkeypatch, capsys):
    argv = _args(context)
    if variant == "mixed":
        argv.append("--check-plan")
    elif variant == "duplicate":
        argv.insert(2, "--run-plan")
    elif variant == "missing":
        argv.pop()
    elif variant == "equals":
        argv[2:4] = ["--plan=" + context.path]
    elif variant == "abbrev":
        argv[2] = "--pl"
    else:
        argv.append("--help")
    with monkeypatch.context() as patch:
        _guard_imports(patch)
        _guard_files(patch)
        _guard_runtime(patch)
        assert cli.main(argv, serve_context=context) == 2
    _result(capsys, "refused")


class _ContextSubclass(serve_cli.ServingLaunchContext):
    pass


class _StrSubclass(str):
    pass


@pytest.mark.parametrize(
    "variant",
    ["absent", "subclass", "path", "pin", "path-subclass", "pin-subclass", "expired",
     "extended", "nonfinite", "nonfloat", "off-thread"],
)
def test_run_requires_exact_supervised_authority(variant, context, monkeypatch, capsys):
    argv = _args(context)
    variants = {
        "absent": None,
        "subclass": _ContextSubclass(
            context.owner, context.path, context.expected_sha256, context.startup_end,
            context.approval, context.evidence, context.gateway,
        ),
        "path": replace(context, path="/synthetic/another-plan"),
        "pin": replace(context, expected_sha256="c" * 64),
        "path-subclass": replace(context, path=_StrSubclass(context.path)),
        "pin-subclass": replace(context, expected_sha256=_StrSubclass(context.expected_sha256)),
        "expired": replace(context, startup_end=monotonic() - 1),
        "extended": replace(context, startup_end=monotonic() + 60),
        "nonfinite": replace(context, startup_end=float("inf")),
        "nonfloat": replace(context, startup_end=int(monotonic()) + 10),
        "off-thread": context,
    }
    selected = variants[variant]
    with ThreadPoolExecutor(max_workers=1) as pool, monkeypatch.context() as patch:
        _guard_imports(patch)
        _guard_files(patch)
        _guard_runtime(patch)
        if variant == "off-thread":
            assert pool.submit(cli.main, argv, serve_context=selected).result(5) == 2
        else:
            assert cli.main(argv, serve_context=selected) == 2
    _result(capsys, "refused")


@pytest.mark.parametrize("argv", [[], ["--help"], ["--version"], ["parity", "--help"], ["doctor"]])
def test_context_cannot_dispatch_another_command(argv, context, monkeypatch, capsys):
    monkeypatch.setattr(cli, "_build_parser", _dormant)
    assert cli.main(argv, serve_context=context) == 2
    _result(capsys, "refused")


def test_context_is_frozen_and_has_no_value_repr(context):
    with pytest.raises(FrozenInstanceError):
        context.path = "/synthetic/replacement"
    assert context.path not in repr(context)
    assert context.expected_sha256 not in repr(context)
    assert not hasattr(context, "__dict__")


def test_supervised_help_and_offline_check_remain_separate(
    context, plan_input, monkeypatch, capsys,
):
    path, fields = plan_input
    digest = _write(path, _wire(fields))
    with monkeypatch.context() as patch:
        _guard_imports(patch)
        _guard_runtime(patch)
        assert cli.main(["serve", "--help"], serve_context=context) == 0
        help_text = capsys.readouterr().out
        assert "--run-plan" in help_text and "trusted supervisor" in help_text
        assert cli.main(
            ["serve", "--check-plan", "--plan", str(path), "--plan-sha256", digest],
            serve_context=context,
        ) == 0
    out, err = capsys.readouterr()
    assert json.loads(out) == {"schema": 1, "status": "plan_checked", "scope": "plan_only"}
    assert err == ""


def test_real_approval_mismatch_refuses_before_read_without_spending_owner(
    context, monkeypatch, capsys,
):
    wrong_evidence = replace(context.evidence, preprocessing_identity="other")
    mismatched = replace(context, evidence=wrong_evidence)
    monkeypatch.setattr(plan_run.plan_supply.plan_file, "read_approved_serving_plan", _dormant)
    assert cli.main(_args(context), serve_context=mismatched) == 2
    assert context.owner.pending_supply is None
    assert context.owner.reconcile() is False
    _result(capsys, "refused")


@pytest.mark.parametrize(("outcome", "code", "status"), [
    (Outcome.CLEAN_STOP, 0, "clean_stop"),
    (Outcome.REFUSED, 2, "refused"),
    (Outcome.CLEANUP_UNCONFIRMED, 3, "cleanup_unconfirmed"),
    ("clean_stop", 3, "cleanup_unconfirmed"),
    (None, 3, "cleanup_unconfirmed"),
    (RuntimeError("synthetic non-authoritative marker"), 3, "cleanup_unconfirmed"),
])
def test_run_forwards_exact_context_and_reports_fixed_outcome(
    outcome, code, status, context, monkeypatch, capsys,
):
    context = replace(context, page_inventory=object())
    calls = []

    def delegate(owner, path, pin, **kwargs):
        calls.append(owner)
        assert owner is context.owner and path is context.path and pin is context.expected_sha256
        assert set(kwargs) == {"startup_end", "approval", "evidence", "gateway", "page_inventory"}
        for field, value in kwargs.items():
            assert value is getattr(context, field)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(counts, "run_serving_plan_with_approved_counts", delegate)
    monkeypatch.setattr(plan_run.ServingPlanRunOwner, "reconcile", _dormant)
    argv = ["serve", "--plan-sha256", context.expected_sha256, "--run-plan", "--plan", context.path]
    assert cli.main(argv, serve_context=context) == code
    assert calls == [context.owner]
    _result(capsys, status)


def test_run_propagates_the_original_interruption_with_owner_retained(context, monkeypatch, capsys):
    interruption = KeyboardInterrupt("synthetic non-authoritative marker")
    pending = object()

    def delegate(owner, *args, **kwargs):
        assert owner is context.owner
        owner._pending_supply = pending
        raise interruption

    monkeypatch.setattr(counts, "run_serving_plan_with_approved_counts", delegate)
    monkeypatch.setattr(plan_run.ServingPlanRunOwner, "reconcile", _dormant)
    with pytest.raises(KeyboardInterrupt) as caught:
        cli.main(_args(context), serve_context=context)
    assert caught.value is interruption
    assert context.owner.pending_supply is pending
    assert capsys.readouterr() == ("", "")


@pytest.mark.parametrize("phase", ["clock", "counts-import", "outcome-import"])
@pytest.mark.parametrize("interrupted", [False, True])
def test_preflight_fault_refuses_or_preserves_interruption(
    phase, interrupted, context, monkeypatch, capsys,
):
    fault_type = KeyboardInterrupt if interrupted else OSError
    fault = fault_type("synthetic observation failed")

    def fail_clock():
        raise fault

    def fail_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == module:
            raise fault
        return real_import(name, globals, locals, fromlist, level)

    real_import = builtins.__import__
    module = {
        "counts-import": "private_online_serving_plan_counts",
        "outcome-import": "private_online_serving_supply_lifetime",
    }.get(phase)
    monkeypatch.setattr(counts, "run_serving_plan_with_approved_counts", _dormant)
    if phase == "clock":
        monkeypatch.setattr(serve_cli, "monotonic", fail_clock)
    else:
        monkeypatch.setattr(builtins, "__import__", fail_import)

    if interrupted:
        with pytest.raises(KeyboardInterrupt) as caught:
            cli.main(_args(context), serve_context=context)
        assert caught.value is fault
        assert capsys.readouterr() == ("", "")
    else:
        assert cli.main(_args(context), serve_context=context) == 2
        _result(capsys, "refused")
    assert context.owner.pending_supply is None
    assert context.owner.reconcile() is False
