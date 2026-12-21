"""Bounded named evaluation command evidence.

Fully default-collected and offline; no model, network, native or
hosted work.  The nodes drive the actual CLI parser and dispatch with
the three required options over owned synthetic files under a private
0700 root, with the genuine named input load, the genuine resource
setup over its real policy admission and existing-only stores, the
real guarded expected selected acquisition over a real selection
namespace and the real resident preparation with its real fixed entry
all running unchanged under one controlled original end, so none of
those owners is its own oracle.  The hardware-driving cohort owner,
the guarded publication transaction and the materialized snapshot
content load are replaced at bounded source-level seams that record
the exact handoff arguments and deliver the real typed records, so
the command's orchestration handoffs and public receipt are proven
without duplicating the lower-layer gates or their fault matrices:
the exact flow and original end across the successful handoffs, the
fixed usage behavior of the real parser, the real refusals before
protected work, the late real phase at a bounded seam with zero later
work, the ordered independent close attempts after acquire and phase
failures, the preserved first interruption, known clean versus
pending cleanup, a bounded close-entry fault over the genuinely held
stores that retains the observed durable receipt with pending
cleanup, and a durable publisher outcome followed by command refusal
without success stdout or sensitive details.  A real failure
before protected work is always distinguished from an assertion
solely on an exception by the observed zero work of the later real
owners.
"""

import io
import json
import os
import subprocess
import sys
import time

import pytest

import test_private_evaluate_declaration as decl_fixture
import test_private_evaluate_encoder_declaration as parser_fixture
import test_private_evaluate_plan as plan_fixture
import test_private_policy_request as ppr_fixture
from slaif_raggedized_helper import cli
from slaif_raggedized_helper import embedding_staging
from slaif_raggedized_helper import evaluation_program as program
from slaif_raggedized_helper import isolated_cpu_embedding as session_module
from slaif_raggedized_helper import private_evaluate_plan as plan
from slaif_raggedized_helper import private_evaluate_resources as resources
from slaif_raggedized_helper import private_evaluate_resident as resident_prep
from slaif_raggedized_helper import private_report_publication as publisher
from slaif_raggedized_helper import query_embedding as resident_module
from slaif_raggedized_helper import raw_snapshot_directory as directory
from slaif_raggedized_helper import raw_snapshot_files as snapshot_files
from slaif_raggedized_helper import raw_snapshot_pin as pin_module
from slaif_raggedized_helper import raw_snapshot_selection as selection
from slaif_raggedized_helper import source_cohort_runner as cohort_runner
from test_isolated_cpu_embedding import FIXED_CLOCK_START, FixedClock

_PLAN_ID = "evaluation-plan"
_SNAPSHOT_ID = "sha256:" + "3" * 64
_GENERATION = 7  # the plan fixture's exact declared snapshot generation
_MANIFEST = b"embedding-manifest-payload-" * 96
_DATASET = b"synthetic-dataset-payload-" * 8
_END = FIXED_CLOCK_START + 30.0

# The real private phase functions, captured once at import before any
# monkeypatching: every witness delegates to these reals, so a
# reinstalled witness never wraps a previous witness or an armed seam.
_REAL_LOAD = plan.load
_REAL_NEW_OWNER = resources.new_owner
_REAL_SETUP = resources.setup
_REAL_PREPARE = resident_prep.prepare
_REAL_ENTER = resident_module.ResidentQueryEncoder._enter_fixed_end
_REAL_ACQUIRE = pin_module.PinOwner._acquire_guarded_expected_selected_data


def _store_root(root, name, children):
    # One existing-only store layout: the private root with its exact
    # namespace children; metadata only, no content.
    store = os.path.join(root, name)
    paths = [store]
    for child in children:
        component = (child,) if type(child) is str else tuple(child)
        paths.append(os.path.join(store, *component))
    for path in paths:
        os.makedirs(path, 0o700)
    return store


def _build(tmp_path, *, supplied=True, manifest=True, generation=_GENERATION):
    # One isolated owned fixture: the 0700 root with the leaves, the
    # genuine policy root, the distinct supplied leaf, the two
    # existing-only store layouts, the real selection namespace with
    # its canonical pointer and 0500 selected target directory, and
    # the reports root; the materialized snapshot content stays at
    # its bounded seam.
    root = str(tmp_path / "root")
    os.makedirs(root, 0o700)
    files = os.path.join(root, "files")
    os.makedirs(files, 0o700)
    policy = os.path.join(root, "policy")
    ppr_fixture._make_root(policy, 1, ppr_fixture._payload())
    supplied_path = os.path.join(files, "supplied.bin")
    if supplied:
        ppr_fixture._write_private(supplied_path, ppr_fixture.CREDENTIAL)
    originals = _store_root(root, "originals", ("blobs", "revisions"))
    derived = _store_root(
        root,
        "derived",
        (
            "derived",
            ("derived", "v1"),
            ("derived", "v1", "objects"),
            ("derived", "v1", "manifests"),
        ),
    )
    snapshots = os.path.join(root, "snapshots")
    os.makedirs(snapshots, 0o700)
    # The nested selection namespace directory is created explicitly at
    # 0700: a plain makedirs would leave it at the umasked default,
    # which the real guarded pin refuses before any full load, while
    # the selected final directory keeps 0500.
    nested = os.path.join(snapshots, "snapshots")
    os.mkdir(nested, 0o700)
    os.chmod(nested, 0o700)
    target = os.path.join(nested, _SNAPSHOT_ID[7:])
    os.mkdir(target, 0o500)
    os.chmod(target, 0o500)
    pointer_path = os.path.join(snapshots, "current.json")
    with open(pointer_path, "wb") as handle:
        handle.write(selection._encode(generation, _SNAPSHOT_ID))
    os.chmod(pointer_path, 0o400)
    reports = os.path.join(root, "reports")
    os.makedirs(reports, 0o700)
    plan_path = os.path.join(files, "plan.json")
    with open(plan_path, "wb") as handle:
        handle.write(plan_fixture._plan_raw())
    os.chmod(plan_path, 0o400)
    dataset_path = os.path.join(files, "dataset.bin")
    with open(dataset_path, "wb") as handle:
        handle.write(_DATASET)
    os.chmod(dataset_path, 0o400)
    manifest_path = os.path.join(files, "manifest.bin")
    if manifest:
        with open(manifest_path, "wb") as handle:
            handle.write(_MANIFEST)
        os.chmod(manifest_path, 0o400)
    enc_path = os.path.join(files, "encoder-declaration.json")
    with open(enc_path, "wb") as handle:
        handle.write(parser_fixture._raw(parser_fixture._obj(manifest=str(manifest_path))))
    os.chmod(enc_path, 0o400)
    paths = decl_fixture._paths(
        plan=plan_path,
        dataset=dataset_path,
        originals=originals,
        derived=derived,
        snapshots=snapshots,
        policy=policy,
        supplied=supplied_path,
        encoder=enc_path,
        reports=reports,
    )
    declaration = os.path.join(files, "declaration.json")
    with open(declaration, "wb") as handle:
        handle.write(decl_fixture._raw(decl_fixture._obj(paths=paths)))
    os.chmod(declaration, 0o400)
    return {
        "root": root,
        "declaration": declaration,
        "originals": originals,
        "derived": derived,
        "snapshots": snapshots,
        "reports": reports,
        "policy": policy,
        "supplied": supplied_path,
    }


def _state():
    return {
        "load_calls": [],
        "owner_calls": [],
        "setup_calls": [],
        "held": None,
        "named_input": None,
        "acquire_calls": [],
        "prepare_calls": [],
        "resident": None,
        "session_entries": [],
        "grade_calls": [],
        "grade_fault": None,
        "publish_calls": [],
        "publish_seen": False,
        "publish_fault": None,
        "publish_late": False,
        "entry_late": False,
        "receipt": publisher.Receipt(
            publisher.Outcome.PUBLISHED,
            publisher.Publication.DURABLE,
            publisher.Cleanup.CLEAN,
        ),
        "loads": [],
        "data": snapshot_files.BoundSnapshotData(
            _SNAPSHOT_ID, b"core", None, None, ()
        ),
        "report": object(),
        "close_order": [],
        "clock": None,
    }


def _forbidden(monkeypatch):
    # Any legacy route, staging or child touch escapes as its own
    # sentinel, so a successful command proves the orchestration
    # boundary.
    sentinel = type("CommandTouch", (Exception,), {})()

    def touch(*args, **kwargs):
        raise sentinel

    for module, name in (
        (embedding_staging, "stage"),
        (embedding_staging, "_stage_fixed_end"),
        (subprocess, "Popen"),
        (cohort_runner, "run_cohort"),
        (program, "run_evaluation"),
        (publisher, "publish"),
    ):
        monkeypatch.setattr(module, name, touch)
    return sentinel


def _install_seams(monkeypatch, state):
    # Delegating witnesses over the real private phase functions:
    # they invoke the real functions unchanged and record the exact
    # handoff arguments and results, so a witnessed refusal still
    # leaves its call recorded.
    def load(declaration_path, plan_id, snapshot_id, end):
        state["load_calls"].append((declaration_path, plan_id, snapshot_id, end))
        result = _REAL_LOAD(declaration_path, plan_id, snapshot_id, end)
        state["named_input"] = result
        return result

    monkeypatch.setattr(plan, "load", load)

    def new_owner(end):
        state["owner_calls"].append(end)
        result = _REAL_NEW_OWNER(end)
        state["held"] = result
        return result

    monkeypatch.setattr(resources, "new_owner", new_owner)

    def setup(owner, named_input, concordance):
        state["setup_calls"].append((owner, named_input, concordance))
        return _REAL_SETUP(owner, named_input, concordance)

    monkeypatch.setattr(resources, "setup", setup)

    def acquire(self, *args, **kwargs):
        state["acquire_calls"].append((self, args, kwargs))
        return _REAL_ACQUIRE(self, *args, **kwargs)

    monkeypatch.setattr(
        pin_module.PinOwner, "_acquire_guarded_expected_selected_data", acquire
    )

    def prepare(named_input, concordance, end):
        state["prepare_calls"].append((named_input, concordance, end))
        result = _REAL_PREPARE(named_input, concordance, end)
        state["resident"] = result
        return result

    monkeypatch.setattr(resident_prep, "prepare", prepare)

    def enter(self):
        result = _REAL_ENTER(self)
        if state["entry_late"]:
            # The late real phase at the bounded seam: the real fixed
            # entry has completed and its internal checks passed, and
            # the command's own cooperative observation decides the
            # refusal.
            state["clock"].advance(31.0)
        return result

    monkeypatch.setattr(
        resident_module.ResidentQueryEncoder, "_enter_fixed_end", enter
    )

    # The hardware-driving cohort owner at its bounded seam: records
    # the exact handoff tuple and delivers the configured refusal or
    # the stand-in owning result.
    def grade(*args):
        state["grade_calls"].append(args)
        if state["grade_fault"] is not None:
            raise state["grade_fault"]
        return state["report"]

    monkeypatch.setattr(cohort_runner, "_current_graded_cohort", grade)

    # The guarded publication at its bounded seam: records the exact
    # handoff and delivers the configured typed receipt or refusal.
    def publish(report, *, directory):
        state["publish_calls"].append((report, directory))
        state["publish_seen"] = True
        if state["publish_fault"] is not None:
            raise state["publish_fault"]
        if state["publish_late"]:
            # The late real transaction at the bounded seam: the
            # command's final check against the same original end
            # decides the refusal.
            state["clock"].advance(31.0)
        return state["receipt"]

    monkeypatch.setattr(publisher, "_publish_current", publish)

    # The materialized snapshot content load stays at its bounded
    # seam over the real guarded acquisition: the exact detached
    # record, no content.
    def load_directory(originals, derived, store_root, snapshot_id):
        state["loads"].append(snapshot_id)
        return state["data"]

    monkeypatch.setattr(directory, "load_directory", load_directory)

    # The hardware-driving session fixed entry: records the exact
    # retained end and performs no stage, tokenizer or child work;
    # the session stays unstarted and closes known clean at release.
    def enter_fixed_end(self, op_end):
        state["session_entries"].append((self, op_end))

    monkeypatch.setattr(
        session_module.IsolatedCPUEmbeddingSession, "_enter_fixed_end",
        enter_fixed_end,
    )


def _witness_closes(monkeypatch, state):
    # Delegating witnesses over the real owner close methods record
    # the exact independent attempt order.
    order = state["close_order"]
    real_resident_close = resident_module.ResidentQueryEncoder.close

    def resident_close(self):
        order.append("resident")
        return real_resident_close(self)

    monkeypatch.setattr(resident_module.ResidentQueryEncoder, "close", resident_close)
    real_pin_close = pin_module.PinOwner.close

    def pin_close(self):
        order.append("pin")
        return real_pin_close(self)

    monkeypatch.setattr(pin_module.PinOwner, "close", pin_close)
    real_resource_close = resources._NamedResourceOwner.close

    def resource_close(self):
        order.append("resource")
        return real_resource_close(self)

    monkeypatch.setattr(resources._NamedResourceOwner, "close", resource_close)


def _prepare(tmp_path, monkeypatch, **build_kwargs):
    fixture = _build(tmp_path, **build_kwargs)
    state = _state()
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    state["clock"] = clock
    monkeypatch.setattr(time, "monotonic", clock)
    _forbidden(monkeypatch)
    _install_seams(monkeypatch, state)
    _witness_closes(monkeypatch, state)
    return fixture, state


def _argv(fixture, plan_id=_PLAN_ID, snapshot_id=_SNAPSHOT_ID):
    return [
        "evaluate",
        "--declaration", fixture["declaration"],
        "--plan", plan_id,
        "--snapshot", snapshot_id,
    ]


def _capture(monkeypatch):
    out, err = io.StringIO(), io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    monkeypatch.setattr(sys, "stderr", err)
    return out, err


def _run_cli(monkeypatch, argv):
    out, err = _capture(monkeypatch)
    code = cli.main(argv)
    return code, out.getvalue(), err.getvalue()


def _receipt_stdout(outcome):
    return (
        json.dumps(
            {"cleanup": "CLEAN", "durability": "DURABLE", "outcome": outcome},
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )


def _refused_stderr(publication, cleanup=None):
    text = "evaluation refused\npublication=" + publication + "\n"
    if cleanup is not None:
        text += "cleanup=" + cleanup + "\n"
    return text


def _arm_release_fault(monkeypatch, state, fault, when="publish"):
    # One real fault at the actual originals store close during
    # release: the held store's own root descriptor close fails once,
    # after the owned seam is observed - the genuine publisher result
    # for "publish", or the guarded grade call for "grade", since the
    # grade-refusal release never reaches publication - so the real
    # store close contract reports its truthful pending state (or
    # keeps the exact interruption identity).
    real_close = os.close

    def observed():
        if when == "publish":
            return state["publish_seen"]
        return len(state["grade_calls"]) >= 1

    def close_spy(fd, *args, **kwargs):
        held = state["held"]
        root_fd = getattr(held._original, "_root_fd", None) if held else None
        if root_fd is not None and fd == root_fd and observed():
            real_close(fd, *args, **kwargs)
            raise fault
        return real_close(fd, *args, **kwargs)

    monkeypatch.setattr(os, "close", close_spy)


def test_cli_parser_usage_refusals_are_parser_behavior(tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch)
    # The three options are required and grammar-gated by the real
    # parser's usage behavior.
    with pytest.raises(SystemExit) as caught:
        _run_cli(monkeypatch, [
            "evaluate", "--declaration", fixture["declaration"],
            "--plan", _PLAN_ID,
        ])
    assert caught.value.code == 2
    with pytest.raises(SystemExit) as caught:
        _run_cli(monkeypatch, [
            "evaluate", "--declaration", fixture["declaration"],
            "--plan", "bad plan", "--snapshot", _SNAPSHOT_ID,
        ])
    assert caught.value.code == 2
    with pytest.raises(SystemExit) as caught:
        _run_cli(monkeypatch, [
            "evaluate", "--declaration", fixture["declaration"],
            "--plan", "_plan", "--snapshot", _SNAPSHOT_ID,
        ])
    assert caught.value.code == 2
    with pytest.raises(SystemExit) as caught:
        _run_cli(monkeypatch, [
            "evaluate", "--declaration", fixture["declaration"],
            "--plan", _PLAN_ID, "--snapshot", "sha256:" + "g" * 64,
        ])
    assert caught.value.code == 2
    # The existing dispatch stays intact.
    with pytest.raises(SystemExit) as caught:
        _run_cli(monkeypatch, ["frobnicate"])
    assert caught.value.code == 2
    # No operation work ran for any usage refusal.
    assert state["load_calls"] == [] and state["owner_calls"] == []
    assert state["setup_calls"] == [] and state["acquire_calls"] == []
    assert state["grade_calls"] == [] and state["publish_calls"] == []


@pytest.mark.parametrize("arm", ("missing-declaration", "wrong-plan-id"))
def test_cli_real_load_refusal_proves_zero_protected_work(tmp_path, monkeypatch, arm):
    fixture, state = _prepare(tmp_path, monkeypatch)
    if arm == "missing-declaration":
        argv = [
            "evaluate",
            "--declaration", fixture["root"] + "/absent-declaration.json",
            "--plan", _PLAN_ID,
            "--snapshot", _SNAPSHOT_ID,
        ]
    else:
        argv = _argv(fixture, plan_id="other-plan")
    code, out, err = _run_cli(monkeypatch, argv)
    assert code == cli.EXIT_ISSUES
    assert out == ""
    assert err == _refused_stderr("NOT_PUBLISHED")
    # The genuine named load was attempted once with the exact
    # arguments under the one bounded original end; the real refusal
    # is not an assertion solely on an exception - every later real
    # owner shows zero work.
    assert len(state["load_calls"]) == 1
    (path, plan_id, snapshot_id, end), = state["load_calls"]
    assert path == (
        fixture["root"] + "/absent-declaration.json"
        if arm == "missing-declaration" else fixture["declaration"]
    )
    assert plan_id == (_PLAN_ID if arm == "missing-declaration" else "other-plan")
    assert snapshot_id == _SNAPSHOT_ID
    assert end == _END
    assert state["owner_calls"] == [] and state["setup_calls"] == []
    assert state["acquire_calls"] == [] and state["prepare_calls"] == []
    assert state["grade_calls"] == [] and state["publish_calls"] == []


def test_cli_real_setup_refusal_proves_zero_later_work(tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch)
    os.unlink(fixture["supplied"])  # the real missing supplied reference
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    assert code == cli.EXIT_ISSUES
    assert out == ""
    assert err == _refused_stderr("NOT_PUBLISHED", "CLEAN")
    # The real fixed-end supplied policy admission refused with zero
    # store opens; every later real owner shows zero work.
    assert len(state["load_calls"]) == 1
    assert len(state["owner_calls"]) == 1 and state["owner_calls"][0] == _END
    assert len(state["setup_calls"]) == 1
    assert state["acquire_calls"] == [] and state["prepare_calls"] == []
    assert state["grade_calls"] == [] and state["publish_calls"] == []
    # The held owner's real close ran; the untouched slots stayed
    # untouched and the refusal stayed known clean.
    # The first entry is the setup's own release pass; the second is
    # the command's independent idempotent re-entry, both known clean.
    assert state["close_order"] == ["resource", "resource"]
    assert state["held"]._original_state is None
    assert state["held"]._derived_state is None


def test_cli_real_pin_refusal_at_locked_pointer_comparison(tmp_path, monkeypatch):
    # The fixture's real selected pointer is constructed at an
    # alternate generation: the real locked pointer comparison refuses
    # the stale selection before the first full load.
    fixture, state = _prepare(tmp_path, monkeypatch, generation=_GENERATION + 1)
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    assert code == cli.EXIT_ISSUES
    assert out == ""
    assert err == _refused_stderr("NOT_PUBLISHED", "CLEAN")
    # The real guarded acquisition was attempted once; the stale
    # pointer was refused at the locked comparison with zero full
    # loads and zero later work.
    assert len(state["acquire_calls"]) == 1
    assert state["loads"] == []
    assert state["prepare_calls"] == []
    assert state["grade_calls"] == [] and state["publish_calls"] == []
    assert state["close_order"] == ["pin", "resource"]


def test_cli_real_resident_refusal_proves_zero_later_work(tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch, manifest=False)
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    assert code == cli.EXIT_ISSUES
    assert out == ""
    assert err == _refused_stderr("NOT_PUBLISHED", "CLEAN")
    # The real guarded acquisition completed; the genuine encoder
    # input load over the real missing manifest refused the
    # preparation with zero grade or publish work.
    assert len(state["acquire_calls"]) == 1
    assert state["loads"] == [_SNAPSHOT_ID, _SNAPSHOT_ID]
    assert len(state["prepare_calls"]) == 1
    assert state["grade_calls"] == [] and state["publish_calls"] == []
    assert state["close_order"] == ["pin", "resource"]
    # The real held owners released known clean.
    assert state["held"]._original_state == "clean"
    assert state["held"]._derived_state == "clean"
    assert state["acquire_calls"][0][0].state == "CLOSED"


@pytest.mark.parametrize("outcome", ("PUBLISHED", "EXISTING"))
def test_cli_dispatch_proves_exact_flow_original_end_and_receipt(
        tmp_path, monkeypatch, outcome):
    fixture, state = _prepare(tmp_path, monkeypatch)
    state["receipt"] = publisher.Receipt(
        publisher.Outcome(outcome),
        publisher.Publication.DURABLE,
        publisher.Cleanup.CLEAN,
    )
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    assert code == cli.EXIT_OK
    assert out == _receipt_stdout(outcome)
    assert err == ""
    # The one bounded original end: established before the named
    # load's first read and passed unchanged to every owner.
    assert len(state["load_calls"]) == 1
    (path, plan_id, snapshot_id, end), = state["load_calls"]
    assert path == fixture["declaration"]
    assert plan_id == _PLAN_ID
    assert snapshot_id == _SNAPSHOT_ID
    assert end == _END
    assert state["owner_calls"] == [_END]
    named_input = state["named_input"]
    concordance = named_input.concordance
    declaration = concordance.declaration
    assert state["setup_calls"][0] == (state["held"], named_input, concordance)
    held = state["held"]
    assert held._end is end
    # The admission's own retained end is observed through the real
    # acquire call, since the successful release clears the slot.
    assert state["acquire_calls"][0][1][0]._end is end
    # The guarded expected selected acquisition: the exact owner's
    # admission and stores, the actual declared snapshots root, the
    # exact concordance snapshot ID and generation, and the original
    # end.
    assert len(state["acquire_calls"]) == 1
    pin, acquire_args, acquire_kwargs = state["acquire_calls"][0]
    # The held owner's successful release clears its admission slot,
    # so the admitted record is compared through the real acquire
    # call that retained it.
    assert acquire_args[1] == held._original
    assert acquire_args[2] == held._derived
    assert acquire_args[3] == declaration.snapshots
    assert acquire_args[4] == concordance.snapshot_id
    assert acquire_args[5] == concordance.generation
    assert acquire_kwargs == {"end": end}
    assert state["loads"] == [_SNAPSHOT_ID, _SNAPSHOT_ID]
    # The genuine unstarted resident preparation retained before its
    # real fixed entry with the same original end.
    assert state["prepare_calls"][0] == (named_input, concordance, end)
    resident = state["resident"]
    assert resident._fixed_end is end
    # The real fixed entry passed the retained end to the exact
    # qualified isolated session entry.
    assert len(state["session_entries"]) == 1
    session, session_end = state["session_entries"][0]
    assert session is resident.cleanup_owner
    assert session_end is end
    # The one guarded graded cohort execution with the exact
    # admission and pin, the named dataset and plan wire, the closed
    # cohort and ordered encoder identities, the declaration's gold
    # IDs, configuration and budgets, and the live resident.
    assert len(state["grade_calls"]) == 1
    grade_args = state["grade_calls"][0]
    assert grade_args[0] is acquire_args[0]
    assert grade_args[1] is pin
    assert grade_args[2] is named_input.dataset
    assert grade_args[3] == concordance.plan_wire
    assert grade_args[4] == concordance.cohort
    assert grade_args[5] == concordance.encoder_identities
    assert grade_args[6] == declaration.gold_ids
    assert grade_args[7] == declaration.config
    assert grade_args[8] == declaration.source_budget
    assert grade_args[9] == declaration.grade_budget
    assert grade_args[10] is resident
    # The actual returned owning grade report published once into
    # the declared reports root.
    assert len(state["publish_calls"]) == 1
    published, reports_root = state["publish_calls"][0]
    assert published is state["report"]
    assert reports_root == declaration.reports
    # Independent reverse-order release of every acquired owner with
    # known clean completion.
    assert state["close_order"] == ["resident", "pin", "resource"]
    assert resident._state == "closed"
    assert session._state == "closed"
    assert pin.state == "CLOSED"
    assert held._admission is None
    assert held._original_state == "clean"
    assert held._derived_state == "clean"


def test_cli_late_real_phase_at_bounded_seam_proves_zero_later_work(
        tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch)
    state["entry_late"] = True
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    assert code == cli.EXIT_ISSUES
    assert out == ""
    assert err == _refused_stderr("NOT_PUBLISHED", "CLEAN")
    # The real fixed entry ran through its real gates; the late
    # bounded phase left zero later work.
    assert len(state["session_entries"]) == 1
    assert state["grade_calls"] == [] and state["publish_calls"] == []
    # Required cleanup continued after expiry, known clean.
    assert state["close_order"] == ["resident", "pin", "resource"]
    assert state["resident"]._state == "closed"
    assert state["resident"].cleanup_owner._state == "closed"
    assert state["acquire_calls"][0][0].state == "CLOSED"
    assert state["held"]._original_state == "clean"
    assert state["held"]._derived_state == "clean"


def test_cli_grade_refusal_releases_acquired_owners_in_reverse_order(
        tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch)
    state["grade_fault"] = cohort_runner.CohortRunnerError(
        cohort_runner.FailurePrefix("T1", 3, 0, 0, 0, 3)
    )
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    assert code == cli.EXIT_ISSUES
    assert out == ""
    assert err == _refused_stderr("NOT_PUBLISHED", "CLEAN")
    # The real guarded grade entry was attempted once and refused;
    # the publisher was never called and the acquired owners released
    # independently in reverse acquisition order, known clean.
    assert len(state["grade_calls"]) == 1
    assert state["publish_calls"] == []
    assert state["close_order"] == ["resident", "pin", "resource"]
    assert state["resident"]._state == "closed"
    assert state["acquire_calls"][0][0].state == "CLOSED"
    assert state["held"]._original_state == "clean"
    assert state["held"]._derived_state == "clean"
    # The private refusal carried no progress detail to the output.
    assert "T1" not in err and fixture["declaration"] not in err


@pytest.mark.parametrize(
    ("publication_value", "cleanup_value"),
    [
        ("NOT_PUBLISHED", "CLEAN"),
        ("CONFLICT", "CLEAN"),
        ("POSSIBLY_PUBLISHED", "PENDING"),
        ("DURABLE", "CLEAN"),
    ],
)
def test_cli_publisher_refusal_preserves_typed_states(
        tmp_path, monkeypatch, publication_value, cleanup_value):
    fixture, state = _prepare(tmp_path, monkeypatch)
    state["publish_fault"] = publisher.PublicationError(
        getattr(publisher.Publication, publication_value),
        getattr(publisher.Cleanup, cleanup_value),
    )
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    assert code == cli.EXIT_ISSUES
    assert out == ""
    assert err == _refused_stderr(publication_value, cleanup_value)
    # One guarded publication transaction, never replayed; the
    # acquired owners released independently in reverse acquisition
    # order.
    assert len(state["publish_calls"]) == 1
    assert state["close_order"] == ["resident", "pin", "resource"]


def test_cli_durable_receipt_pending_release_refuses_without_success_stdout(
        tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch)
    _arm_release_fault(monkeypatch, state, OSError("unknown result"))
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    assert code == cli.EXIT_ISSUES
    # The genuine durable publisher result is retained with no
    # success delivery and no sensitive detail.
    assert out == ""
    assert err == _refused_stderr("DURABLE", "PENDING")
    assert len(state["publish_calls"]) == 1
    assert fixture["declaration"] not in err
    assert _SNAPSHOT_ID not in err and _PLAN_ID not in err
    assert state["close_order"] == ["resident", "pin", "resource"]
    assert state["held"]._original_state == "pending"
    assert state["held"]._derived_state == "clean"


def test_cli_durable_receipt_close_entry_fault_retains_durable_pending(
        tmp_path, monkeypatch):
    # One bounded owned ordinary fault at the resource close entry:
    # the command's own release attempt faults before the owner's
    # close bookkeeping, leaving both genuinely acquired stores open
    # and the owner's state fields unbooked, so the observed durable
    # receipt cannot be delivered as a normal result.
    real_resource_close = resources._NamedResourceOwner.close
    fixture, state = _prepare(tmp_path, monkeypatch)
    fault = OSError("close entry refused")
    armed = True

    def entry_close(self):
        nonlocal armed
        state["close_order"].append("resource")
        if armed:
            armed = False
            raise fault
        return real_resource_close(self)

    monkeypatch.setattr(resources._NamedResourceOwner, "close", entry_close)
    try:
        code, out, err = _run_cli(monkeypatch, _argv(fixture))
        assert code == cli.EXIT_ISSUES
        # The observed DURABLE receipt is retained with no success
        # delivery; both held stores remain open, so the cleanup
        # stays PENDING and the fault detail stays private.
        assert out == ""
        assert err == _refused_stderr("DURABLE", "PENDING")
        assert "close entry refused" not in err
        assert state["close_order"] == ["resident", "pin", "resource"]
        assert state["held"]._original_state is None
        assert state["held"]._derived_state is None
        assert state["held"]._original._closed is False
        assert state["held"]._derived._closed is False
    finally:
        # The final test teardown uses the retained real close, so
        # the synthetic resources are released known clean even when
        # an assertion fails.
        real_resource_close(state["held"])
        assert state["held"]._original_state == "clean"
        assert state["held"]._derived_state == "clean"


def test_cli_durable_receipt_late_final_check_refuses_without_success_stdout(
        tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch)
    state["publish_late"] = True
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    assert code == cli.EXIT_ISSUES
    assert out == ""
    # The durable transaction is retained against the same original
    # end; the release stayed known clean.
    assert err == _refused_stderr("DURABLE", "CLEAN")
    assert len(state["publish_calls"]) == 1
    assert state["close_order"] == ["resident", "pin", "resource"]
    assert state["resident"]._state == "closed"
    assert state["held"]._original_state == "clean"
    assert state["held"]._derived_state == "clean"


def test_cli_preserves_first_interruption_from_phase(tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch)
    marker = type("Interruption", (BaseException,), {})()
    state["grade_fault"] = marker
    out, err = _capture(monkeypatch)
    with pytest.raises(BaseException) as caught:
        cli.main(_argv(fixture))
    # The actual first interruption keeps its identity; the
    # independent release pass still ran in full order before it, and
    # no stdout or stderr was written.
    assert caught.value is marker
    assert out.getvalue() == "" and err.getvalue() == ""
    assert state["close_order"] == ["resident", "pin", "resource"]
    # The retained operation frame cleared the local owned references
    # on the interruption exit, so the traceback holds no store
    # object through a release-decision local.
    frame = None
    tb = caught.value.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_name == "run_command":
            frame = tb.tb_frame
            break
        tb = tb.tb_next
    assert frame is not None
    assert frame.f_locals.get("store") is None


def test_cli_close_interruption_after_ordinary_failure_keeps_identity(
        tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch)
    state["grade_fault"] = cohort_runner.CohortRunnerError(
        cohort_runner.FailurePrefix("T1", 3, 0, 0, 0, 3)
    )
    marker = type("Interruption", (BaseException,), {})()
    _arm_release_fault(monkeypatch, state, marker, when="grade")
    out, err = _capture(monkeypatch)
    with pytest.raises(BaseException) as caught:
        cli.main(_argv(fixture))
    # The first non-ordinary interruption from the real store close
    # contract keeps its identity over the earlier ordinary refusal
    # and every later close fault.
    assert caught.value is marker
    assert out.getvalue() == "" and err.getvalue() == ""
    assert state["close_order"] == ["resident", "pin", "resource"]


def test_cli_later_ordinary_close_fault_keeps_refusal_private(
        tmp_path, monkeypatch):
    fixture, state = _prepare(tmp_path, monkeypatch)
    state["grade_fault"] = cohort_runner.CohortRunnerError(
        cohort_runner.FailurePrefix("T1", 3, 0, 0, 0, 3)
    )
    _arm_release_fault(monkeypatch, state, OSError("unknown result"), when="grade")
    code, out, err = _run_cli(monkeypatch, _argv(fixture))
    # A later ordinary close fault never replaces the fixed ordinary
    # refusal, which stays private of the fault detail.
    assert code == cli.EXIT_ISSUES
    assert out == ""
    assert err == _refused_stderr("NOT_PUBLISHED", "PENDING")
    assert "unknown result" not in err and "T1" not in err
    assert state["close_order"] == ["resident", "pin", "resource"]
