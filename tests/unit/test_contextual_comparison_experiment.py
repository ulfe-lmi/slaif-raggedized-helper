"""Fixed common-experiment comparison evidence
(OAP PAR-011-COMPARISON-EXPERIMENT-A).

The companion check of the fixed original-source checker is exercised
over two admitted variant experiment declarations that share the same
admitted dataset and cohort data the single-run preflight consumed.
The real declared dataset and plan-wire fixtures drive the actual
cohort input admission, the actual plan-wire admission and the actual
program plan admission and producer query records; the controlled
cohort fixture's recorded lower delegates stay uninvoked, so every
case is structural evidence only.  A fixed experiment matches while
the independent per-artifact selection identifiers and the
snapshot-bound query identifiers genuinely differ; a different cohort
or split, a changed declared judgment, cutoff or policy, and a changed
query or authority metadata are refused with the fixed content-free
error.  No selector, atomic pair operation, actual score, source,
native, model or network use.  The existing source-projection
contract and its witnessed pins stay intact.
"""
import dataclasses
import json
import re
import time

import pytest

import test_evaluation_plan_wire as wire_fixture
import test_source_cohort_runner as fixture
from slaif_raggedized_helper import contextual_comparison as comparison
from slaif_raggedized_helper import evaluation_plan_wire as wire
from slaif_raggedized_helper import evaluation_program as program
from slaif_raggedized_helper import source_bound_stage_loss as binder
from slaif_raggedized_helper import source_cohort_runner as runner
from slaif_raggedized_helper import text_evaluation_dataset as dataset_module

_BUDGET = program.GradeBudget(*program._MAX_BUDGET)


def _preflight(monkeypatch, count=2):
    """The genuine single-run preflight admission up to source use."""
    args, kwargs, calls, _ = fixture.controlled(monkeypatch, count)
    clock = runner._Deadline(time.monotonic(), 120000)
    dataset, selected, selection, _ = runner._input_admission(
        *args,
        kwargs["grants"],
        kwargs["restrictions"],
        kwargs["config"],
        kwargs["budget"],
        clock,
    )
    return args, kwargs, calls, dataset, selected, selection


def _plan_obj(dataset, cohort, judgments=None, **overrides):
    if judgments is None:
        judgments = [
            {"case_id": case_id,
             "gold": [[wire_fixture._chunk(index * 100, j), j % 4]
                      for j in range(2)]}
            for index, case_id in enumerate(cohort.case_ids)
        ]
    obj = {
        "schema": 1,
        "plan_id": "plan-a",
        "dataset_id": dataset.dataset_id,
        "split_id": dataset.split_id,
        "snapshot_id": "sha256:" + "3" * 64,
        "generation": 1,
        "catalog_id": "sha256:" + "4" * 64,
        "protocol_id": "protocol",
        "unknown_policy": wire_fixture._UNKNOWN_POLICY,
        "overlap_policy": wire_fixture._OVERLAP_POLICY,
        "cutoffs": [20, 60],
        "judgments": judgments,
    }
    obj.update(overrides)
    return obj


def _side(plan, dataset, cohort, selected, queries, selection):
    return comparison._ExperimentSide(
        plan, dataset, cohort, tuple(selected), tuple(queries),
        selection, _BUDGET)


def _admitted_entries(dataset, grants, restrictions):
    clock = runner._Deadline(time.monotonic(), 120000)
    meter = runner._Meter(_BUDGET.local_work, _BUDGET.local_payload, clock.check)
    return tuple(
        (case, *binder._admit_authority(
            grants, restrictions, case.scope, meter, clock.check))
        for case in dataset.cases)


def _refuse(side_a, side_b):
    with pytest.raises(comparison.ComparisonError) as caught:
        comparison._common_experiment_identity(side_a, side_b)
    assert caught.value.args == ("comparison experiment identity refused",)
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None


def test_fixed_experiment_matches_across_distinct_variant_identifiers(monkeypatch):
    args, _kwargs, calls, dataset, selected, selection = _preflight(monkeypatch)
    cohort = args[5]
    queries = args[6]
    assert selection == "FULL_ADMITTED_SPLIT"
    plan_a = wire.admit(wire_fixture._render(_plan_obj(
        dataset, cohort, plan_id="plan-a", snapshot_id="sha256:" + "3" * 64,
        generation=1, catalog_id="sha256:" + "4" * 64)))
    plan_b = wire.admit(wire_fixture._render(_plan_obj(
        dataset, cohort, plan_id="plan-b", snapshot_id="sha256:" + "5" * 64,
        generation=2, catalog_id="sha256:" + "6" * 64)))
    # The independent per-artifact selection identifiers genuinely differ.
    assert (plan_a.plan_id, plan_a.snapshot_id, plan_a.catalog_id,
            plan_a.generation) != (plan_b.plan_id, plan_b.snapshot_id,
                                   plan_b.catalog_id, plan_b.generation)
    side_a = _side(plan_a, dataset, cohort, selected, queries, selection)
    side_b = _side(plan_b, dataset, cohort, selected, queries, selection)
    common = comparison._common_experiment_identity(side_a, side_b)
    assert comparison._common_experiment_identity(side_b, side_a) == common
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", common) is not None
    # The snapshot-bound query identifiers are variant-bound by the
    # existing identity formula and genuinely differ per artifact.
    clock = runner._Deadline(time.monotonic(), 120000)
    expected_a = program._expected_queries(
        plan_a, selected, queries,
        runner._Meter(_BUDGET.local_work, _BUDGET.local_payload, clock.check),
        clock)
    expected_b = program._expected_queries(
        plan_b, selected, queries,
        runner._Meter(_BUDGET.local_work, _BUDGET.local_payload, clock.check),
        clock)
    assert tuple(e[0] for e in expected_a) != tuple(e[0] for e in expected_b)
    assert calls == []
    print("phases=fixed_experiment_match:1,variant_identifiers_differ:1")


def test_different_cohort_or_split_refuses(monkeypatch):
    args, _kwargs, _calls, dataset, selected, selection = _preflight(monkeypatch)
    cohort = args[5]
    queries = args[6]
    case_ids = cohort.case_ids
    plan_a = wire.admit(wire_fixture._render(_plan_obj(dataset, cohort)))
    side_a = _side(plan_a, dataset, cohort, selected, queries, selection)

    # A consistent admitted subset cohort: a genuinely different cohort
    # over the same admitted split.
    subset = case_ids[:1]
    cohort_b = runner.Cohort(cohort.split, subset)
    selected_b = tuple(entry for entry, case_id in zip(selected, case_ids)
                       if case_id in subset)
    _refuse(side_a, _side(
        wire.admit(wire_fixture._render(_plan_obj(dataset, cohort_b))),
        dataset, cohort_b, selected_b, queries[:1], "DECLARED_SUBSET"))

    # A different split label breaks the ordered cohort binding.
    other = "held_out" if cohort.split == "tuning" else "tuning"
    _refuse(side_a, _side(
        plan_a, dataset, runner.Cohort(other, case_ids), selected, queries,
        selection))

    # Reordered case IDs do not bind against the admitted dataset order.
    _refuse(side_a, _side(
        plan_a, dataset,
        runner.Cohort(cohort.split, (case_ids[1], case_ids[0])),
        selected, queries, selection))

    # A plan declared for a different dataset or split is refused by the
    # existing evaluation-plan admission against the actual dataset.
    _refuse(side_a, _side(
        wire.admit(wire_fixture._render(_plan_obj(
            dataset, cohort, dataset_id="sha256:" + "f" * 64))),
        dataset, cohort, selected, queries, selection))
    _refuse(side_a, _side(
        wire.admit(wire_fixture._render(_plan_obj(
            dataset, cohort, split_id="sha256:" + "f" * 64))),
        dataset, cohort, selected, queries, selection))
    print("phases=cohort_split_refusal:5")


def test_changed_declared_judgment_refuses(monkeypatch):
    args, _kwargs, _calls, dataset, selected, selection = _preflight(monkeypatch)
    cohort = args[5]
    queries = args[6]
    plan_a = wire.admit(wire_fixture._render(_plan_obj(dataset, cohort)))
    side_a = _side(plan_a, dataset, cohort, selected, queries, selection)

    def refuse(**overrides):
        _refuse(side_a, _side(
            wire.admit(wire_fixture._render(_plan_obj(dataset, cohort,
                                                     **overrides))),
            dataset, cohort, selected, queries, selection))

    base = _plan_obj(dataset, cohort)
    # Changed declared judgment gold.
    gold = [dict(item) for item in base["judgments"]]
    gold[0] = dict(gold[0], gold=[[wire_fixture._chunk(999999, 0), 0]])
    refuse(judgments=gold)
    # Changed declared judgment grade.
    gold = [dict(item) for item in base["judgments"]]
    gold[0] = dict(gold[0], gold=[[wire_fixture._chunk(0, 0), 3]])
    refuse(judgments=gold)
    # Changed judgment case ID (ascending, so the wire admits it) breaks
    # the selected-case binding in the existing plan admission.
    gold = [dict(item) for item in base["judgments"]]
    gold[1] = dict(gold[1], case_id="case002")
    refuse(judgments=gold)
    # Changed fixed cutoffs.
    refuse(cutoffs=[20, 60, 80])
    # Changed existing protocol, unknown-grade and overlap policies.
    refuse(protocol_id="protocol-b")
    # The wire fixes the two policy literals, so a changed one is
    # witnessed through a manually built plan refused by the existing
    # plan admission.
    _refuse(side_a, _side(
        dataclasses.replace(plan_a, unknown_policy="OTHER"),
        dataset, cohort, selected, queries, selection))
    _refuse(side_a, _side(
        dataclasses.replace(plan_a, overlap_policy="ALL_CHUNK_IDS"),
        dataset, cohort, selected, queries, selection))
    print("phases=judgment_policy_refusal:7")


def test_changed_query_authority_metadata_refuses(monkeypatch):
    args, kwargs, _calls, dataset, selected, selection = _preflight(monkeypatch)
    cohort = args[5]
    queries = args[6]
    plan_a = wire.admit(wire_fixture._render(_plan_obj(dataset, cohort)))
    side_a = _side(plan_a, dataset, cohort, selected, queries, selection)

    first, *rest = queries

    def refuse_queries(modified):
        _refuse(side_a, _side(plan_a, dataset, cohort, selected, modified,
                              selection))

    # Changed query metadata fields.
    refuse_queries((dataclasses.replace(first, payload=b"\x00" * 1024), *rest))
    refuse_queries((dataclasses.replace(first, space_id="b" * 64), *rest))
    refuse_queries((
        dataclasses.replace(first, definition_fingerprint="sha256:" + "b" * 64),
        *rest))
    refuse_queries((dataclasses.replace(first, policy_id="b" * 64), *rest))
    refuse_queries((
        dataclasses.replace(first, execution_fingerprint="b" * 64), *rest))

    # Changed declared authority metadata over the same case scope.
    grants_b = kwargs["grants"].model_copy(
        update={"corpora": kwargs["grants"].corpora + ("other-corpus",)})
    selected_b = _admitted_entries(dataset, grants_b, kwargs["restrictions"])
    _refuse(side_a, _side(plan_a, dataset, cohort, selected_b, queries,
                          selection))

    # A changed question is a different admitted dataset.
    data = json.loads(fixture.make_data(2))
    data["cases"][0]["question"] = "Changed synthetic question 0?"
    data_b = json.dumps(data, sort_keys=True, ensure_ascii=True,
                        separators=(",", ":")).encode()
    dataset_b = dataset_module.admit(data_b)
    assert dataset_b != dataset
    _refuse(side_a, _side(
        wire.admit(wire_fixture._render(_plan_obj(dataset_b, cohort))),
        dataset_b, cohort,
        _admitted_entries(dataset_b, kwargs["grants"], kwargs["restrictions"]),
        queries, selection))

    # A different Case value under the same admitted case ID is refused
    # by the exact case-value binding (the question digest alone would
    # not witness it).
    entries = list(selected)
    changed = dataclasses.replace(entries[0][0], answerability="answerable")
    assert changed.case_id == entries[0][0].case_id and changed != entries[0][0]
    entries[0] = (changed, *entries[0][1:])
    _refuse(side_a, _side(plan_a, dataset, cohort, tuple(entries), queries,
                          selection))
    print("phases=query_authority_refusal:8")


def test_existing_source_check_contract_stays_intact():
    # The companion addition keeps the fixed source checker contract:
    # same module-private name, same fixed message, same content-free
    # refusal, no __all__.
    assert not hasattr(comparison, "__all__")
    assert comparison._MESSAGE == "comparison source identity refused"
    assert (comparison._EXPERIMENT_MESSAGE
            == "comparison experiment identity refused")
    assert issubclass(comparison.ComparisonError, ValueError)
    with pytest.raises(comparison.ComparisonError) as caught:
        comparison._common_source_identity(object(), object())
    assert caught.value.args == ("comparison source identity refused",)
    assert caught.value.__cause__ is None
    # The existing source boundary raises from inside its handler: the
    # caught exception is suppressed, not retained as a cause.
    assert caught.value.__suppress_context__ is True
    print("phases=source_contract_intact:1")
