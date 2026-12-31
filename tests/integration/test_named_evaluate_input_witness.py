"""Owned named evaluation input witness materialization and load proof.

Offline synthetic fixtures only: every named input root is a private
temporary directory owned by the test and every byte is generated here
or held by the reviewed composition fixtures this module imports as
helpers.  It reuses the genuine current graded-cohort positive fixture
of test_current_graded_cohort_composition exactly: the actual selected
snapshot through the real raw snapshot selector and PinOwner, the
actual source namespaces, the synthetic current policy installed from
the actual held membership, the genuine tokenizer and the hosted test
CPU worker fixture of the guarded encoder transport scenario, with its
measured native and CPU runtimes and the exact declaration and
manifest values already produced by the actual owners - the graded
emitter plan wire, the canonical held-out dataset and declared Gold
IDs of the whole-batch a/c projection, the declared cohort budgets and
the actual resident identity tuple.  The materializer writes the six
exact named inputs - the private named declaration, Plan wire,
dataset, encoder declaration, raw manifest and raw supplied file -
into one test-owned 0700 root with bounded single-link leaves - the
five named input files at 0600 and the supplied supplied_bytes file at
0400 - re-observes the reader's exact physical requirements, and
proves the typed records with the standard pure named admissions; it
never invokes the named command.  The supplied leaf carries the
matching synthetic supplied_bytes of the actual source policy fixture,
whose principal the installed policy payload verifies, and the
encoder declaration serializes the full actual nominal worker policy
field set of the measured fixture encoder.  The one hosted input
witness then invokes the genuine private_evaluate_plan.load and
private_evaluate_encoder_input.load with the exact requested plan and
snapshot, and the genuine fixed-end supplied_bytes admission over the
supplied leaf and declared policy root, all under the one original
exact finite float monotonic end established only after all
fixture-building work, verifies the admitted nominal values and the
exact retained bytes, and releases every test-owned resource.  No
local native witness execution: only the configured hosted CI
executes the one hosted node, and local proof of this module is
collection only.
"""
import hashlib
import json
import os
import stat
import sys
import time
from dataclasses import dataclass, fields
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from slaif_raggedized_helper import cpu_embedding_worker as cpu  # noqa: E402
from slaif_raggedized_helper import evaluation_plan_wire as plan_wire  # noqa: E402
from slaif_raggedized_helper import evaluation_program as program  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    private_evaluate_supplied as supplied_bytes,
    private_evaluate_declaration as declaration,
    private_evaluate_encoder_declaration as encoder_declaration,
    private_evaluate_encoder_input as encoder_input,
)
from slaif_raggedized_helper import private_policy_capture as capture  # noqa: E402
from slaif_raggedized_helper import private_evaluate_plan as plan  # noqa: E402
from slaif_raggedized_helper import source_cohort_runner as runner  # noqa: E402
from slaif_raggedized_helper import supplied_policy_wire as spw  # noqa: E402
from slaif_raggedized_helper import text_evaluation_dataset  # noqa: E402
import test_current_cohort_encoder_producer_composition as producer_fixture  # noqa: E402
import test_current_grade_catalog_composition as grade_fixture  # noqa: E402
import test_current_graded_cohort_composition as graded_fixture  # noqa: E402
import test_current_gold_dispatch_composition as gold_fixture  # noqa: E402
import test_guarded_encoder_transport_composition as transport  # noqa: E402

_PLAN_ID = "plan"
_SPLIT = "held_out"
_CASES = ("h1", "h4")
_CONFIG_ID = "cgc-cfg"
_DECLARATION_ID = "cgc-declaration"


@dataclass(frozen=True)
class NamedInputs:
    """The six exact materialized named inputs and their pure records."""

    named_root: Path
    reports: Path
    declaration_path: Path
    plan_path: Path
    dataset_path: Path
    encoder_path: Path
    manifest_path: Path
    supplied_path: Path
    declaration_raw: bytes
    encoder_raw: bytes
    declaration: object
    plan_record: object
    encoder_record: object


def _budget_dict(record):
    return {item.name: getattr(record, item.name) for item in fields(record)}


def _write_leaf(root, name, data, mode):
    """One test-owned single-link leaf under the 0700 named root."""
    path = root / name
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            view = view[written:]
        os.fsync(fd)
    finally:
        os.close(fd)
    os.chmod(str(path), mode)
    return path


def materialize_named_inputs(tmp_path, sc, ctx, policy_root, admitted, wire,
                             dataset, declared, payload, identity):
    """Materialize the six exact named inputs in one test-owned 0700 root.

    Reused by the later actual command test: this helper only writes
    the exact bytes and purely admits them through the standard named
    fixtures; it never invokes the named command.  ``sc`` is the
    guarded encoder transport scenario (the hosted test CPU worker
    fixture with its measured runtimes and manifest), ``ctx`` the
    owned support context with the actual selected snapshot, and
    ``admitted``, ``wire``, ``dataset``, ``declared``, ``payload`` and
    ``identity`` the exact graded-cohort positive values; ``payload``
    is the installed policy payload of the actual source policy
    fixture whose matching synthetic supplied_bytes the supplied leaf
    carries.
    """
    named_root = tmp_path / "named"
    named_root.mkdir(mode=0o700)
    os.chmod(str(named_root), 0o700)
    reports = named_root / "reports"
    reports.mkdir(mode=0o700)
    os.chmod(str(reports), 0o700)

    manifest_path = _write_leaf(named_root, "manifest.json", sc["raw"], 0o600)
    dataset_path = _write_leaf(named_root, "dataset.json", dataset, 0o600)
    # The installed policy fixture's matching synthetic supplied
    # value: the actual source policy fixture's supplied_bytes, a
    # single-link 0400 leaf under the 0700 named root.
    supplied_path = _write_leaf(
        named_root, "supplied.bin", gold_fixture.SUPPLIED, 0o400)
    plan_path = _write_leaf(named_root, "plan.json", wire, 0o600)

    encoder_obj = {
        "schema": 1,
        "manifest": str(manifest_path),
        "artifact_root": str(sc["root"]),
        "checkpoint_revision": sc["definition"].checkpoint_revision,
        "checkpoint_sha256": sc["definition"].checkpoint_sha256,
        "tokenizer_sha256": sc["token"].sha256,
        "inventory_id": sc["inv"].inventory_id,
        "tokenizer_runtime": {
            "root": str(sc["runtime"].root),
            "packages": str(sc["runtime"].packages),
        },
        "cpu_runtime": {
            "root": str(sc["cpu_runtime"].root),
            "packages": str(sc["cpu_runtime"].packages),
        },
        # The measured fixture encoder's exact nominal policy field
        # set, never the default null policy.
        "worker_policy": _budget_dict(sc["policy"]),
    }
    encoder_raw = json.dumps(
        encoder_obj, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")
    encoder_path = _write_leaf(named_root, "encoder.json", encoder_raw, 0o600)

    # Both stores of the actual source fixture share the one real
    # namespace root, which the declaration references twice.
    store_root = str(ctx.originals.root)
    paths = {
        "plan": str(plan_path),
        "dataset": str(dataset_path),
        "originals": store_root,
        "derived": store_root,
        "snapshots": str(ctx.root),
        "policy": str(policy_root),
        "supplied": str(supplied_path),
        "encoder": str(encoder_path),
        "reports": str(reports),
    }
    declaration_obj = {
        "schema": 1,
        "plan_id": _PLAN_ID,
        "split": _SPLIT,
        "paths": paths,
        "config_id": _CONFIG_ID,
        "declaration_id": _DECLARATION_ID,
        "source_budget": _budget_dict(runner.Budget(*runner._MAX_BUDGET)),
        "grade_budget": _budget_dict(program.GradeBudget(*program._MAX_BUDGET)),
        "encoder_identity": list(identity),
        "gold_ids": list(declared),
    }
    declaration_raw = json.dumps(
        declaration_obj, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")
    declaration_path = _write_leaf(named_root, "declaration.json",
                                   declaration_raw, 0o600)

    # The reader's exact physical requirements, re-observed on the
    # materialized bytes before any loader may run.
    for path, mode in (
        (declaration_path, 0o600), (plan_path, 0o600),
        (dataset_path, 0o600), (encoder_path, 0o600),
        (manifest_path, 0o600), (supplied_path, 0o400),
    ):
        st = os.lstat(str(path))
        assert stat.S_ISREG(st.st_mode)
        assert st.st_uid == os.getuid() == os.geteuid()
        assert stat.S_IMODE(st.st_mode) == mode
        assert st.st_nlink == 1
    st = os.lstat(str(named_root))
    assert stat.S_ISDIR(st.st_mode)
    assert st.st_uid == os.geteuid()
    assert stat.S_IMODE(st.st_mode) == 0o700

    # The standard pure named admissions supply the typed records over
    # the exact materialized bytes.
    record = declaration.admit(declaration_raw)
    assert record.plan_id == _PLAN_ID
    assert (record.plan, record.dataset, record.supplied, record.encoder,
            record.reports) == (str(plan_path), str(dataset_path),
                                str(supplied_path), str(encoder_path),
                                str(reports))
    assert (record.originals, record.derived, record.snapshots,
            record.policy) == (store_root, store_root, str(ctx.root),
                               str(policy_root))
    assert record.config == runner.Config(_CONFIG_ID, _DECLARATION_ID)
    assert record.source_budget == runner.Budget(*runner._MAX_BUDGET)
    assert record.grade_budget == program.GradeBudget(*program._MAX_BUDGET)
    assert record.encoder_identity == tuple(identity)
    assert record.gold_ids == tuple(declared)
    plan_record = plan_wire.admit(wire)
    assert (plan_record.plan_id, plan_record.snapshot_id) == (
        _PLAN_ID, ctx.snapshot_id)
    assert plan_record.generation == ctx.pointer_generation
    assert (plan_record.dataset_id, plan_record.split_id) == (
        admitted.dataset_id, admitted.split_id)
    assert tuple(plan_record.cutoffs) == (20, 60)
    assert [case.case_id for case in plan_record.judgments] == list(_CASES)
    encoder_record = encoder_declaration.admit(encoder_raw)
    assert encoder_record.manifest == str(manifest_path)
    assert encoder_record.artifact_root == str(sc["root"])
    assert encoder_record.definition == sc["definition"]
    assert encoder_record.tokenizer_definition == sc["token"]
    assert encoder_record.inventory_id == sc["inv"].inventory_id
    assert encoder_record.tokenizer_runtime == sc["runtime"]
    assert encoder_record.cpu_runtime == sc["cpu_runtime"]
    assert encoder_record.worker_policy == sc["policy"]
    # The supplied supplied_bytes's provenance: the installed policy
    # payload's actual principal verifies exactly that supplied_bytes.
    policy = spw.admit_policy_bytes(payload)
    assert policy.principals[0].principal_id == gold_fixture.PRINCIPAL_ID
    assert policy.principals[0].verifier == hashlib.sha256(
        gold_fixture.SUPPLIED).digest()

    return NamedInputs(
        named_root=named_root, reports=reports,
        declaration_path=declaration_path, plan_path=plan_path,
        dataset_path=dataset_path, encoder_path=encoder_path,
        manifest_path=manifest_path, supplied_path=supplied_path,
        declaration_raw=declaration_raw, encoder_raw=encoder_raw,
        declaration=record, plan_record=plan_record,
        encoder_record=encoder_record)


def test_named_input_witness_materializes_and_loads_exact_inputs(
        tmp_path, monkeypatch):
    real_argv = cpu._argv
    encoder_root = tmp_path / "encoder"
    encoder_root.mkdir(mode=0o700)
    sc = transport._scenario(encoder_root, monkeypatch, real_argv)
    sc["encoder"].__enter__()
    ctx = owner = None
    try:
        session = sc["encoder"].cleanup_owner
        worker_child = session._worker._child
        token_child = session._tokenizer._child
        expected = transport._expected_tuple(session)
        (ctx, dataset, bundle_ids, owner, policy_root, _reader, payload) = (
            producer_fixture._scenario(tmp_path, monkeypatch, expected))
        try:
            ctx.pointer_generation = owner.value.pointer.generation
            # All fixture-building work completes before the command's
            # original end: the actual selected pointer generation, the
            # canonical held-out dataset with the actual whole-batch
            # a/c projection and declared Gold IDs, and the exact
            # graded plan wire with the paired case order.
            a, _c, _b = ctx.chunk_ids
            dataset_ac, declared, _member_b = graded_fixture._projected_declaration(
                owner, dataset, bundle_ids)
            admitted = text_evaluation_dataset.admit(dataset_ac)
            assert admitted.case_count == 5
            assert admitted.gold_atom_count == 6
            assert len(declared) == 2
            wire = grade_fixture._plan_wire(
                ctx, admitted, ctx.catalog_id,
                (("h1", ((a, 3),)), ("h4", ())),
            )
            bundle = materialize_named_inputs(
                tmp_path, sc, ctx, policy_root, admitted, wire,
                dataset_ac, declared, payload, expected)
            # The command's one original exact finite float monotonic
            # end is established only after all fixture-building work.
            end = time.monotonic() + 30.0
            named = plan.load(str(bundle.declaration_path), _PLAN_ID,
                              ctx.snapshot_id, end)
            loaded = encoder_input.load(named.concordance.declaration, end)
            # The genuine loaders return the exact typed records and
            # the exact retained bytes.
            assert named.concordance.declaration == bundle.declaration
            assert named.concordance.plan_wire == wire
            assert named.concordance.snapshot_id == ctx.snapshot_id
            assert named.concordance.generation == ctx.pointer_generation
            assert named.concordance.cohort == runner.Cohort(_SPLIT, _CASES)
            assert named.concordance.encoder_identities == (expected, expected)
            assert named.dataset == dataset_ac
            assert loaded.declaration == bundle.encoder_record
            assert loaded.declaration.manifest == str(bundle.manifest_path)
            assert loaded.declaration.worker_policy == sc["policy"]
            assert loaded.manifest == sc["raw"]
            assert bundle.supplied_path.read_bytes() == gold_fixture.SUPPLIED
            # The genuine fixed-end admission over the supplied leaf
            # and the declared policy root, under the same original
            # end.
            reader = capture.PolicyCaptureReader(
                named.concordance.declaration.policy)
            admission = supplied_bytes._evaluate_supplied_file_fixed_end(
                reader, str(bundle.supplied_path), end=end)
            assert admission.principal_id == gold_fixture.PRINCIPAL_ID
            assert admission.operations == gold_fixture.OPERATIONS
            assert admission._invalid is False
            assert admission._end == end
        finally:
            gold_fixture._close_owned(ctx, owner)
    finally:
        sc["encoder"].close()
    # Reaping evidence: the real cleanup reaped both real children.
    assert worker_child.poll() is not None and token_child.poll() is not None
