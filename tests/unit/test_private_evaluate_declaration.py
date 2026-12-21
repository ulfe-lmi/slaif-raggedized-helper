"""Pure named evaluation declaration evidence; no source, native, model or network.

Fully default-collected and offline.  The valid case drives the exact
existing nominal Config, Budget and GradeBudget against the manually
read dataclass field sets, so the admission is never its own oracle, and
it proves the frozen record, the content-free repr, the inclusive
65,536-byte and 128-Gold boundaries, and the ordered-versus-sorted JSON
equivalence mapping to identical exact DTO fields with nonzero
inclusive-cap budget values - all with the filesystem and clock
sentinels installed, so any touch would normalize to the fixed refusal
instead of returning a record.  The refusal matrix is a bounded fixed
list of malformed, oversized, nested, duplicate, wrong-type,
noncanonical field-count, invalid-path, invalid-identifier,
invalid-digest and invalid-integer cases, each driving one fixed
content-free refusal.  The construction-unreached regression installs a
``BaseException`` sentinel as ``json.loads``: it escapes the
implementation's broad ``Exception`` handling, so if the strict depth
check and the decoder's pre-conversion hooks failed to refuse an input,
the sentinel would surface instead of :class:`DeclarationError`.  The
sentinel is a monkeypatched attribute of the real ``json`` module
(auto-restored): no fake modules, no ``sys.modules`` pollution.
"""

import builtins
import dataclasses
import json
import os
import time

import pytest

from slaif_raggedized_helper import evaluation_program as program
from slaif_raggedized_helper import private_evaluate_declaration as decl
from slaif_raggedized_helper import source_cohort_runner as runner

_MESSAGE = "private named evaluation declaration refused"
_MAX_RAW = 65536
_SOURCE_FIELDS = tuple(item.name for item in dataclasses.fields(runner.Budget))
_GRADE_FIELDS = tuple(item.name for item in dataclasses.fields(program.GradeBudget))

_BARE_A = "a" * 64
_BARE_B = "b" * 64
_BARE_C = "c" * 64
_BARE_D = "d" * 64
_GOLD_A = "1" * 64
_GOLD_B = "2" * 64
_GOLD_C = "3" * 64


def _paths(**overrides):
    paths = {
        "plan": "/srv/raggedized/evaluation/plan.json",
        "dataset": "/srv/raggedized/evaluation/dataset.json",
        "originals": "/srv/raggedized/originals",
        "derived": "/srv/raggedized/derived",
        "snapshots": "/srv/raggedized/snapshots",
        "policy": "/srv/raggedized/policy.json",
        "supplied": "/srv/raggedized/supplied.json",
        "encoder": "/srv/raggedized/encoder.json",
        "reports": "/srv/raggedized/reports",
    }
    paths.update(overrides)
    return paths


def _obj(**overrides):
    obj = {
        "schema": 1,
        "plan_id": "evaluation-plan",
        "split": "held_out",
        "paths": _paths(),
        "config_id": "config-one",
        "declaration_id": "declaration-one",
        "source_budget": {name: 0 for name in _SOURCE_FIELDS},
        "grade_budget": {name: 0 for name in _GRADE_FIELDS},
        "encoder_identity": [_BARE_A, "sha256:" + _BARE_B, _BARE_C, _BARE_D],
        "gold_ids": [_GOLD_A, _GOLD_B, _GOLD_C],
    }
    obj.update(overrides)
    return obj


def _raw(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def test_valid_declaration_proves_exact_dtos_and_immutable_inputs(monkeypatch):
    # The filesystem and clock sentinels normalize any touch to the
    # fixed refusal, so admission success proves the pure boundary.
    touch = type("FSClockTouch", (Exception,), {})()

    def refuse(*args, **kwargs):
        raise touch

    for module, name in (
        (builtins, "open"),
        (os, "open"),
        (os, "stat"),
        (os, "access"),
        (time, "time"),
        (time, "monotonic"),
        (time, "perf_counter"),
    ):
        monkeypatch.setattr(module, name, refuse)

    original = _raw(_obj())
    record = decl.admit(original)
    assert original == _raw(_obj())

    assert type(record) is decl.NamedDeclaration
    assert record.plan_id == "evaluation-plan"
    assert record.split == "held_out"
    assert (
        record.plan,
        record.dataset,
        record.originals,
        record.derived,
        record.snapshots,
        record.policy,
        record.supplied,
        record.encoder,
        record.reports,
    ) == tuple(_paths().values())
    assert type(record.config) is runner.Config
    assert (record.config.config_id, record.config.declaration_id) == (
        "config-one",
        "declaration-one",
    )
    assert type(record.source_budget) is runner.Budget
    assert tuple(
        getattr(record.source_budget, item.name)
        for item in dataclasses.fields(runner.Budget)
    ) == (0,) * len(_SOURCE_FIELDS)
    assert type(record.grade_budget) is program.GradeBudget
    assert tuple(
        getattr(record.grade_budget, item.name)
        for item in dataclasses.fields(program.GradeBudget)
    ) == (0,) * len(_GRADE_FIELDS)
    assert record.encoder_identity == (_BARE_A, "sha256:" + _BARE_B, _BARE_C, _BARE_D)
    assert record.gold_ids == (_GOLD_A, _GOLD_B, _GOLD_C)

    # The closed record is immutable and its repr carries no path,
    # identifier, digest or budget value.
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.plan_id = "other"
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.source_budget.source_directories = 1
    rendered = repr(record)
    for value in (
        "evaluation-plan",
        "config-one",
        "/srv/raggedized/evaluation/plan.json",
        _GOLD_A,
        "sha256:" + _BARE_B,
    ):
        assert value not in rendered

    # The hard length boundary: exactly 65,536 bytes is admitted with
    # the identical content...
    padded = original + b" " * (_MAX_RAW - len(original))
    assert len(padded) == _MAX_RAW
    assert decl.admit(padded).plan_id == record.plan_id
    # ...and the 128 Gold boundary is inclusive with sorted unique
    # bare digests.
    many_gold = sorted({format(index, "064x") for index in range(128)})
    assert len(decl.admit(_raw(_obj(gold_ids=many_gold))).gold_ids) == 128

    # The same DTO values with sorted JSON keys admit to the identical
    # exact DTO fields: the budget objects are exact field sets
    # independent of serialization order, always built in the current
    # dataclass field order with the matching cap positions, here with
    # nonzero inclusive-cap values.
    source_caps = tuple(runner._MAX_BUDGET)
    grade_caps = tuple(program._MAX_BUDGET)
    capped = _obj(
        source_budget={name: cap for name, cap in zip(_SOURCE_FIELDS, source_caps)},
        grade_budget={name: cap for name, cap in zip(_GRADE_FIELDS, grade_caps)},
    )
    ordered_raw = json.dumps(capped, separators=(",", ":"), ensure_ascii=True).encode()
    sorted_raw = json.dumps(
        capped, separators=(",", ":"), ensure_ascii=True, sort_keys=True
    ).encode()
    ordered_record = decl.admit(ordered_raw)
    sorted_record = decl.admit(sorted_raw)
    assert tuple(
        getattr(ordered_record, item.name)
        for item in dataclasses.fields(decl.NamedDeclaration)
    ) == tuple(
        getattr(sorted_record, item.name)
        for item in dataclasses.fields(decl.NamedDeclaration)
    )
    assert tuple(
        getattr(ordered_record.source_budget, item.name)
        for item in dataclasses.fields(runner.Budget)
    ) == source_caps
    assert tuple(
        getattr(ordered_record.grade_budget, item.name)
        for item in dataclasses.fields(program.GradeBudget)
    ) == grade_caps


def _refusal_cases():
    """The bounded fixed refusal matrix."""
    cases = []

    def case(name, raw):
        cases.append((name, raw))

    # exact bytes type and the hard 1..65,536 envelope
    case("not-bytes-str", "x" * 4096)
    case("not-bytes-bytearray", bytearray(b"{}"))
    case("not-bytes-memoryview", memoryview(b"{}"))
    case("not-bytes-none", None)
    case("not-bytes-int", 0)
    case("empty-bytes", b"")
    case("oversized-bytes", b" " * (_MAX_RAW + 1))

    # UTF-8 strict decode
    case("invalid-utf8", b"\xff\xfe{}")
    case(
        "lone-surrogate-escape",
        _raw(_obj()).replace(b'"held_out"', b'"\\ud800"'),
    )
    case(
        "unpaired-high-surrogate",
        _raw(_obj()).replace(b'"held_out"', b'"\\ud83d"'),
    )

    # one JSON document, exact lexical form
    case("truncated", _raw(_obj())[:-1])
    case("trailing-content", _raw(_obj()) + b"{}")
    case("trailing-content-2", _raw(_obj()) + b" 1")
    case("root-array", b"[]")
    case("root-string", b'"x"')
    case("root-int", b"1")
    case("root-true", b"true")
    case("root-null", b"null")
    case("whitespace-only", b"   ")
    case("unclosed-string", b'{"schema":1,"plan_id":')
    case("bad-escape", b'{"plan_id":"a\\qb"}')
    case("short-u-escape", b'{"plan_id":"a\\u00"}')
    case("non-hex-u-escape", b'{"plan_id":"a\\u00ZZ"}')
    case("raw-control-in-string", b'{"plan_id":"a\nb"}')
    case("missing-colon", b'{"schema" 1}')
    case("trailing-comma", b'{"schema":1,}')
    case("nested-beyond-depth", b'{"a":' * 65 + b"1" + b"}" * 65)

    # float and nonstandard constant refusals
    case("float-value", b'{"schema":1.0}')
    case("exponent-value", b'{"schema":1e3}')
    case("negative-zero-float", b'{"schema":-0.0}')
    case("const-nan", b'{"schema":NaN}')
    case("const-infinity", b'{"schema":Infinity}')
    case("const-neg-infinity", b'{"schema":-Infinity}')

    # integer token bound (16 digits before conversion)
    case("int-17-digits", b'{"schema":10000000000000000}')
    case("int-leading-zero", b'{"schema":01}')
    case("int-plus-sign", b'{"schema":+1}')
    case("int-minus-alone", b'{"schema":-}')

    # duplicate keys, including equivalent escapes
    case("duplicate-top-key", b'{"schema":1,"schema":1}')
    case("duplicate-escape-key", b'{"schema":1,"\\u0070lan_id":"x","plan_id":"y"}')

    # exact top-level key set
    missing = dict(_obj())
    del missing["gold_ids"]
    case("missing-top-key", _raw(missing))
    extra = dict(_obj())
    extra["snapshot_id"] = "sha256:" + _BARE_A
    case("extra-top-key", _raw(extra))

    # schema and identifiers
    case("schema-two", _raw(_obj(schema=2)))
    case("schema-string", _raw(_obj(schema="1")))
    case("schema-true", _raw(_obj(schema=True)))
    case("plan-id-empty", _raw(_obj(plan_id="")))
    case("plan-id-leading-punct", _raw(_obj(plan_id="-plan")))
    case("plan-id-129", _raw(_obj(plan_id="a" * 129)))
    case("plan-id-non-ascii", _raw(_obj(plan_id="\u0161k")))
    case("config-id-empty", _raw(_obj(config_id="")))
    case("declaration-id-129", _raw(_obj(declaration_id="b" * 129)))

    # split
    case("split-tune", _raw(_obj(split="tune")))
    case("split-heldout", _raw(_obj(split="heldout")))
    case("split-int", _raw(_obj(split=1)))

    # paths: exact keys and the existing bounded absolute reference grammar
    bad_paths = {
        "path-relative": {"plan": "srv/plan.json"},
        "path-slash-only": {"plan": "/"},
        "path-double-slash": {"plan": "/a//b"},
        "path-dot-component": {"plan": "/./a"},
        "path-dotdot-component": {"plan": "/a/../b"},
        "path-66-components": {"plan": "/a" * 65 + "/b"},
        "path-long-total": {"plan": "/" + "/".join("a" * 255 for _ in range(17))},
        "path-long-component": {"plan": "/" + "a" * 256},
        "path-control-char": {"plan": "/a\x01b"},
    }
    for name, overrides in bad_paths.items():
        case(name, _raw(_obj(paths=_paths(**overrides))))
    no_reports = {k: v for k, v in _paths().items() if k != "reports"}
    case("paths-missing-key", _raw(_obj(paths=no_reports)))
    extra_path = dict(_paths())
    extra_path["extra"] = "/srv/raggedized/extra"
    case("paths-extra-key", _raw(_obj(paths=extra_path)))
    case("path-not-string", _raw(_obj(paths=_paths(plan=5))))

    # budgets: exact field sets, exact ints 0..cap at the field positions
    source_budget = {name: 0 for name in _SOURCE_FIELDS}
    grade_budget = {name: 0 for name in _GRADE_FIELDS}
    case("source-budget-not-object", _raw(_obj(source_budget=0)))
    case(
        "source-budget-missing-field",
        _raw(_obj(source_budget=dict(list(source_budget.items())[:-1]))),
    )
    source_extra = dict(source_budget)
    source_extra["extra_field"] = 0
    case("source-budget-extra-field", _raw(_obj(source_budget=source_extra)))
    source_negative = dict(source_budget)
    source_negative[_SOURCE_FIELDS[0]] = -1
    case("source-budget-negative", _raw(_obj(source_budget=source_negative)))
    source_over = dict(source_budget)
    source_over[_SOURCE_FIELDS[0]] = runner._MAX_BUDGET[0] + 1
    case("source-budget-over-cap", _raw(_obj(source_budget=source_over)))
    source_string = dict(source_budget)
    source_string[_SOURCE_FIELDS[1]] = "0"
    case("source-budget-string", _raw(_obj(source_budget=source_string)))
    source_bool = dict(source_budget)
    source_bool[_SOURCE_FIELDS[2]] = True
    case("source-budget-bool", _raw(_obj(source_budget=source_bool)))
    grade_over = dict(grade_budget)
    grade_over[_GRADE_FIELDS[0]] = program._MAX_BUDGET[0] + 1
    case("grade-budget-over-cap", _raw(_obj(grade_budget=grade_over)))
    grade_negative = dict(grade_budget)
    grade_negative[_GRADE_FIELDS[1]] = -1
    case("grade-budget-negative", _raw(_obj(grade_budget=grade_negative)))
    case(
        "grade-budget-missing-field",
        _raw(_obj(grade_budget=dict(list(grade_budget.items())[:-1]))),
    )

    # encoder identity: one ordered four-field tuple
    case(
        "encoder-three",
        _raw(_obj(encoder_identity=[_BARE_A, "sha256:" + _BARE_B, _BARE_C])),
    )
    case(
        "encoder-five",
        _raw(_obj(encoder_identity=[_BARE_A, "sha256:" + _BARE_B, _BARE_C, _BARE_D,
                                   _BARE_A])),
    )
    case(
        "encoder-first-prefixed",
        _raw(_obj(encoder_identity=["sha256:" + _BARE_A, "sha256:" + _BARE_B,
                                   _BARE_C, _BARE_D])),
    )
    case(
        "encoder-second-bare",
        _raw(_obj(encoder_identity=[_BARE_A, _BARE_B, _BARE_C, _BARE_D])),
    )
    case(
        "encoder-63-hex",
        _raw(_obj(encoder_identity=[_BARE_A[:63], "sha256:" + _BARE_B,
                                   _BARE_C, _BARE_D])),
    )
    case(
        "encoder-65-hex",
        _raw(_obj(encoder_identity=[_BARE_A + "a", "sha256:" + _BARE_B,
                                   _BARE_C, _BARE_D])),
    )
    case(
        "encoder-upper-hex",
        _raw(_obj(encoder_identity=["A" * 64, "sha256:" + _BARE_B,
                                   _BARE_C, _BARE_D])),
    )
    case(
        "encoder-not-string",
        _raw(_obj(encoder_identity=[1, "sha256:" + _BARE_B, _BARE_C, _BARE_D])),
    )
    case("encoder-not-list", _raw(_obj(encoder_identity="x")))

    # Gold IDs: sorted unique bare digests, up to 128
    case(
        "gold-129",
        _raw(_obj(gold_ids=sorted({format(i, "064x") for i in range(129)}))),
    )
    case("gold-duplicate", _raw(_obj(gold_ids=[_GOLD_A, _GOLD_A])))
    case("gold-descending", _raw(_obj(gold_ids=[_GOLD_B, _GOLD_A])))
    case("gold-63-hex", _raw(_obj(gold_ids=[_GOLD_A[:63]])))
    case("gold-upper-hex", _raw(_obj(gold_ids=["F" * 64])))
    case("gold-prefixed", _raw(_obj(gold_ids=["sha256:" + _GOLD_A])))
    case("gold-not-string", _raw(_obj(gold_ids=[1])))
    case("gold-not-list", _raw(_obj(gold_ids="x")))

    return cases


def test_bounded_refusal_matrix(monkeypatch):
    for name, raw in _refusal_cases():
        with pytest.raises(decl.DeclarationError) as excinfo:
            decl.admit(raw)
        assert str(excinfo.value) == _MESSAGE
        assert excinfo.value.__cause__ is None
        assert excinfo.value.__context__ is None

    # first non-Exception identity: the sentinel escapes the broad
    # Exception handling unchanged while the scan-refused input still
    # normalizes to the fixed refusal
    sentinel = type("InterruptSentinel", (BaseException,), {})()

    def interrupt(*args, **kwargs):
        raise sentinel

    monkeypatch.setattr(json, "loads", interrupt)
    with pytest.raises(type(sentinel)) as sentinel_info:
        decl.admit(_raw(_obj()))
    assert sentinel_info.value is sentinel
    with pytest.raises(decl.DeclarationError):
        decl.admit(b"")
