"""Pure named evaluation plan concordance evidence; no source, native, model or network.

Fully default-collected and offline.  The valid case drives the genuine
declaration and Plan wire admissions through delegating witnesses that
invoke the real private functions unchanged and record call order,
arguments and results, so neither parser is its own oracle; it proves
the consistent selected IDs and the generation from the admitted Plan,
the exact nominal cohort, the per-case declared resident identity
tuples, the preserved Plan wire bytes, the declaration bytes staying out
of the result, the frozen record and the content-free repr - with the
filesystem sentinels and the bounded forbidden execution seams
installed, so any touch would surface instead of returning a record.
The refusal matrix is a bounded fixed list of invalid requests, invalid
or late ends at each established phase, wrong declared or wire names,
different explicit versus wire snapshot IDs, genuine malformed inputs
and the actual first interruption from the actual parser seams; each
drives one fixed content-free refusal with suppressed cause, and the
witnesses affirm the corresponding later parser remains uncalled.  The
sentinels are monkeypatched attributes of the real ``json`` and the
real private modules (auto-restored): no fake modules, no
``sys.modules`` pollution.
"""

import builtins
import dataclasses
import json
import os
import time
import traceback

import pytest

import test_private_evaluate_declaration as decl_fixture
import test_private_evaluation_preflight as preflight_fixture
from slaif_raggedized_helper import evaluation_plan_wire as wire
from slaif_raggedized_helper import evaluation_program as program
from slaif_raggedized_helper import private_evaluate_declaration as decl
from slaif_raggedized_helper import private_evaluate_plan as prelude
from slaif_raggedized_helper import source_cohort_runner as runner

_MESSAGE = "private named evaluation plan concordance refused"
_PLAN_ID = "evaluation-plan"
_SNAPSHOT_ID = "sha256:" + "3" * 64
_GENERATION = 7
_BASE = 100.0
_END = 129.0


def _plan_obj(**overrides):
    obj = {
        "schema": 1,
        "plan_id": _PLAN_ID,
        "dataset_id": "sha256:" + "1" * 64,
        "split_id": "sha256:" + "2" * 64,
        "snapshot_id": _SNAPSHOT_ID,
        "generation": _GENERATION,
        "catalog_id": "sha256:" + "4" * 64,
        "protocol_id": "protocol",
        "unknown_policy": "UNJUDGED_AS_ZERO_DIAGNOSTIC",
        "overlap_policy": "EXPLICIT_CHUNK_IDS_ONLY",
        "cutoffs": [20, 60],
        "judgments": [
            {"case_id": "case000", "gold": [["sha256:" + "a" * 64, 2]]},
            {"case_id": "case001", "gold": []},
            {"case_id": "case002",
             "gold": [["sha256:" + "b" * 64, 1], ["sha256:" + "c" * 64, 3]]},
        ],
    }
    obj.update(overrides)
    return obj


def _plan_raw(**overrides):
    return json.dumps(
        _plan_obj(**overrides), separators=(",", ":"), ensure_ascii=True
    ).encode("utf-8")


def _install_clock(monkeypatch, values):
    """One controlled monotonic clock: a constant or a finite sequence."""
    if type(values) is float:
        monkeypatch.setattr(time, "monotonic", lambda: values)
        return
    sequence = iter(values)
    monkeypatch.setattr(time, "monotonic", lambda: next(sequence))


def _witness_admits(monkeypatch, real_declaration, real_wire):
    """Delegating witnesses record the real parser call order and bytes.

    Each witness invokes the real private function unchanged and appends
    the label, the exact argument and the real result; a witnessed
    refusal still leaves its call recorded.
    """
    calls = []

    def install(real, label):
        def witness(raw):
            calls.append((label, raw))
            result = real(raw)
            calls[-1] = (label, raw, result)
            return result

        return witness

    monkeypatch.setattr(decl, "admit", install(real_declaration, "declaration"))
    monkeypatch.setattr(wire, "admit", install(real_wire, "wire"))
    return calls


def _witness_names(calls):
    return [item[0] for item in calls]


def test_valid_prelude_proves_exact_concordance_and_nominal_records(monkeypatch):
    # The filesystem sentinels and the forbidden execution seams
    # normalize any touch to an escaping sentinel, so admission success
    # proves the pure concordance boundary.
    touch = type("FSClockTouch", (Exception,), {})()

    def refuse(*args, **kwargs):
        raise touch

    for module, name in (
        (builtins, "open"),
        (os, "open"),
        (os, "stat"),
        (os, "access"),
        (time, "time"),
        (time, "perf_counter"),
    ):
        monkeypatch.setattr(module, name, refuse)
    preflight_fixture.no_execution_boundaries(monkeypatch)
    _install_clock(monkeypatch, [_BASE, _BASE + 0.1, _BASE + 0.2])
    calls = _witness_admits(monkeypatch, decl.admit, wire.admit)

    declaration_raw = decl_fixture._raw(decl_fixture._obj())
    plan_raw = _plan_raw()
    record = prelude.admit(declaration_raw, plan_raw, _PLAN_ID, _SNAPSHOT_ID, _END)

    # One actual byte admission per input on the successful path, in
    # order, over the exact bytes.
    assert _witness_names(calls) == ["declaration", "wire"]
    assert calls[0][1] is declaration_raw
    assert calls[1][1] is plan_raw

    assert type(record) is prelude.PlanConcordance
    # The admitted declaration is retained by identity, and its exact
    # existing nominal DTOs stay the nominal types.
    assert record.declaration is calls[0][2]
    assert type(record.declaration) is decl.NamedDeclaration
    assert type(record.declaration.config) is runner.Config
    assert type(record.declaration.source_budget) is runner.Budget
    assert type(record.declaration.grade_budget) is program.GradeBudget
    # The exact Plan wire bytes are preserved by identity for the later
    # genuine check; the snapshot ID is the admitted one and the
    # generation comes only from the admitted Plan.
    assert record.plan_wire is plan_raw
    assert record.snapshot_id == _SNAPSHOT_ID
    assert record.generation == _GENERATION
    # The exact existing nominal source Cohort holds the trusted
    # declaration split and the Plan judgment case IDs in admitted
    # order, with one declared resident identity tuple per ordered case.
    assert type(record.cohort) is runner.Cohort
    assert record.cohort.split == "held_out"
    assert record.cohort.case_ids == ("case000", "case001", "case002")
    declared = record.declaration.encoder_identity
    assert declared == (
        decl_fixture._BARE_A,
        "sha256:" + decl_fixture._BARE_B,
        decl_fixture._BARE_C,
        decl_fixture._BARE_D,
    )
    assert record.encoder_identities == (declared, declared, declared)

    # The input declaration bytes stay out of the result, and no Plan
    # object is retained.
    values = [getattr(record, item.name) for item in dataclasses.fields(record)]
    assert declaration_raw not in values
    assert not any(type(value) is program.Plan for value in values)

    # The closed record is immutable and its repr carries no
    # identifier, digest, path or case value.
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.snapshot_id = "other"
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.generation = 8
    rendered = repr(record)
    for value in (
        "evaluation-plan",
        "case000",
        "declaration-one",
        _SNAPSHOT_ID,
        "/srv/raggedized/evaluation/plan.json",
        decl_fixture._BARE_A,
        "sha256:" + decl_fixture._BARE_B,
    ):
        assert value not in rendered


def _refusal_cases():
    """The bounded fixed refusal matrix.

    Each case: name, the controlled clock (one constant or a finite
    sequence), the expected witnessed declaration and wire admission
    counts, and the exact call arguments.
    """
    valid_decl = decl_fixture._raw(decl_fixture._obj())
    valid_plan = _plan_raw()
    cases = []

    def case(name, clock, expect_declaration, expect_wire, **overrides):
        args = {
            "declaration_raw": valid_decl,
            "plan_raw": valid_plan,
            "plan_id": _PLAN_ID,
            "snapshot_id": _SNAPSHOT_ID,
            "end": _END,
        }
        args.update(overrides)
        cases.append((name, clock, expect_declaration, expect_wire, args))

    # invalid requests, checked before the first parser
    case("request-plan-id-int", _BASE, 0, 0, plan_id=5)
    case("request-plan-id-bytes", _BASE, 0, 0, plan_id=b"evaluation-plan")
    case("request-plan-id-empty", _BASE, 0, 0, plan_id="")
    case("request-plan-id-leading-punct", _BASE, 0, 0, plan_id="-plan")
    case("request-plan-id-129", _BASE, 0, 0, plan_id="a" * 129)
    case("request-plan-id-non-ascii", _BASE, 0, 0, plan_id="plan\u0161")
    case("request-snapshot-id-int", _BASE, 0, 0, snapshot_id=5)
    case("request-snapshot-id-bare", _BASE, 0, 0, snapshot_id="3" * 64)
    case("request-snapshot-id-63", _BASE, 0, 0, snapshot_id="sha256:" + "3" * 63)
    case("request-snapshot-id-65", _BASE, 0, 0, snapshot_id="sha256:" + "3" * 65)
    case("request-snapshot-id-upper", _BASE, 0, 0, snapshot_id="sha256:" + "C" * 64)
    case("request-snapshot-id-sha257", _BASE, 0, 0, snapshot_id="sha257:" + "3" * 64)

    # invalid or late end before any parser
    case("end-int", _BASE, 0, 0, end=129)
    case("end-str", _BASE, 0, 0, end="129.0")
    case("end-none", _BASE, 0, 0, end=None)
    case("end-nan", _BASE, 0, 0, end=float("nan"))
    case("end-positive-infinity", _BASE, 0, 0, end=float("inf"))
    case("end-negative-infinity", _BASE, 0, 0, end=float("-inf"))
    case("end-already-elapsed", _BASE, 0, 0, end=99.9)
    case("end-remaining-zero", _BASE, 0, 0, end=100.0)
    case("end-remaining-over-30", _BASE, 0, 0, end=130.000001)

    # the declaration seam: one actual declaration admission, the Plan
    # parser stays uncalled
    case("declaration-not-bytes", _BASE, 1, 0, declaration_raw="x" * 4096)
    case("declaration-empty", _BASE, 1, 0, declaration_raw=b"")
    case("declaration-malformed", _BASE, 1, 0, declaration_raw=b'{"schema":')
    case(
        "declaration-wrong-name",
        _BASE,
        1,
        0,
        declaration_raw=decl_fixture._raw(decl_fixture._obj(plan_id="other-plan")),
    )

    # late end between the actual parser calls
    case("late-between-parsers", [_BASE, _BASE + 31.0], 1, 0)

    # the wire seam: both actual admissions reached once
    case("wire-not-bytes", _BASE, 1, 1, plan_raw="x" * 4096)
    case("wire-empty", _BASE, 1, 1, plan_raw=b"")
    case("wire-malformed", _BASE, 1, 1, plan_raw=b'{"schema":1,')
    case("wire-wrong-plan-id", _BASE, 1, 1, plan_raw=_plan_raw(plan_id="other-plan"))
    case(
        "wire-wrong-snapshot",
        _BASE,
        1,
        1,
        plan_raw=_plan_raw(snapshot_id="sha256:" + "9" * 64),
    )

    # late end after result assembly
    case("late-after-assembly", [_BASE, _BASE + 0.1, _BASE + 31.0], 1, 1)

    return cases


def test_bounded_refusal_matrix(monkeypatch):
    preflight_fixture.no_execution_boundaries(monkeypatch)
    real_declaration = decl.admit
    real_wire = wire.admit
    for name, clock, expect_declaration, expect_wire, args in _refusal_cases():
        _install_clock(monkeypatch, clock)
        calls = _witness_admits(monkeypatch, real_declaration, real_wire)
        with pytest.raises(prelude.PlanConcordanceError) as excinfo:
            prelude.admit(**args)
        value = excinfo.value
        # the one fixed ordinary boundary with suppressed parser cause
        assert type(value) is prelude.PlanConcordanceError
        assert str(value) == _MESSAGE
        assert value.__cause__ is None
        assert value.__context__ is None
        # the earlier refusal leaves the later work uncalled
        names = _witness_names(calls)
        assert names.count("declaration") == expect_declaration
        assert names.count("wire") == expect_wire
        if expect_wire == 0:
            assert "wire" not in names
        if expect_declaration == 0:
            assert "declaration" not in names

    # The actual first interruption from the actual parser seams: the
    # BaseException sentinel escapes the broad Exception handling
    # unchanged, and the corresponding later parser stays uncalled.
    real_loads = json.loads
    sentinel = type("PreludeInterruptSentinel", (BaseException,), {})()

    def interrupt(*args, **kwargs):
        raise sentinel

    _install_clock(monkeypatch, _BASE)
    calls = _witness_admits(monkeypatch, real_declaration, real_wire)
    monkeypatch.setattr(json, "loads", interrupt)
    with pytest.raises(type(sentinel)) as info:
        prelude.admit(
            decl_fixture._raw(decl_fixture._obj()),
            _plan_raw(),
            _PLAN_ID,
            _SNAPSHOT_ID,
            _END,
        )
    assert info.value is sentinel
    assert _witness_names(calls) == ["declaration"]

    def interrupt_second(count):
        def wrapper(*args, **kwargs):
            count[0] += 1
            if count[0] == 1:
                return real_loads(*args, **kwargs)
            raise sentinel

        return wrapper

    _install_clock(monkeypatch, [_BASE, _BASE + 0.1])
    calls = _witness_admits(monkeypatch, real_declaration, real_wire)
    monkeypatch.setattr(json, "loads", interrupt_second([0]))
    with pytest.raises(type(sentinel)) as info:
        prelude.admit(
            decl_fixture._raw(decl_fixture._obj()),
            _plan_raw(),
            _PLAN_ID,
            _SNAPSHOT_ID,
            _END,
        )
    assert info.value is sentinel
    assert _witness_names(calls) == ["declaration", "wire"]

    # The fixed ordinary refusal display during unrelated caller
    # recovery: a synthetic incidental caller exception raised and
    # caught around the call stays out of the formatted refusal chain
    # for every ordinary refusal arm, including the two parser arms.
    monkeypatch.setattr(json, "loads", real_loads)
    display_base = {
        "declaration_raw": decl_fixture._raw(decl_fixture._obj()),
        "plan_raw": _plan_raw(),
        "plan_id": _PLAN_ID,
        "snapshot_id": _SNAPSHOT_ID,
        "end": _END,
    }
    display_cases = (
        ({"plan_id": None}, (), "invalid request grammar"),
        ({"end": _BASE}, (_BASE,), "expired at entry"),
        (
            {
                "declaration_raw": decl_fixture._raw(
                    decl_fixture._obj(plan_id="other-plan")
                )
            },
            (_BASE,),
            "genuine declaration name mismatch",
        ),
        (
            {"plan_raw": _plan_raw(snapshot_id="sha256:" + "4" * 64)},
            (_BASE, _BASE + 0.1),
            "genuine Plan snapshot mismatch",
        ),
        ({}, (_BASE, _BASE + 0.1, _END), "expired after result assembly"),
        ({"declaration_raw": b"{"}, (_BASE,), "declaration parser refusal"),
        ({"plan_raw": b"{"}, (_BASE, _BASE + 0.1), "Plan parser refusal"),
    )
    for changes, clocks, label in display_cases:
        arguments = dict(display_base)
        arguments.update(changes)
        assert _display_suppressed(monkeypatch, clocks, arguments) is True, label


def _display_suppressed(monkeypatch, clocks, arguments):
    """One bounded caller-recovery display case for the fixed refusal.

    A synthetic incidental caller exception is raised and caught around
    the call, and the formatted refusal chain must stay content-free:
    the marker never appears, the fixed message holds, and no caught
    parser cause is retained.
    """
    marker = "synthetic incidental caller exception marker"
    original = ValueError(marker)
    _install_clock(monkeypatch, clocks)
    error = None
    try:
        raise original
    except ValueError:
        try:
            prelude.admit(**arguments)
        except prelude.PlanConcordanceError as caught:
            error = caught
    assert error is not None
    assert type(error) is prelude.PlanConcordanceError
    assert error.__cause__ is None
    assert str(error) == _MESSAGE
    rendered = "".join(traceback.format_exception(error))
    return marker not in rendered
