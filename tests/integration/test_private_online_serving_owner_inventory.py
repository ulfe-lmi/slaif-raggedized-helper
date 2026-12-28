"""Approved v2 owners through the actual selected enriched startup reader."""

from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import context_bundle_inputs as bundle_inputs
from slaif_raggedized_helper import context_job_plan as job_plan
from slaif_raggedized_helper import enriched_snapshot_partitions as enriched
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import private_online_serving_owner_inventory as inventory
from slaif_raggedized_helper import raw_snapshot_selection as selection
from slaif_raggedized_helper.enriched_snapshot_partitions import OwnerDeclaration
from slaif_raggedized_helper.ingestion_store import load as load_bundle
from slaif_raggedized_helper.schema import fingerprint

import test_contextualization_command_builder as command_fixture
import test_contextualization_owned_reuse as job_fixture
import test_contextualization_section_command_builder as section_fixture
from test_enriched_snapshot_directory_composition import materialize
from test_enriched_snapshot_files_composition import enc, rehash
from test_enriched_snapshot_selection_composition import final_core_of
from test_enriched_snapshot_source_rows_composition import _durable_evidence
from test_owned_enriched_dual_partition_composition import dual  # noqa: F401
from test_parent_request_seam_composition import GRANTS_OK, TEMPLATE_ID, make_builder
import test_private_online_startup_snapshot_identity as startup_fixture
from test_private_online_startup_snapshot_identity import startup_selected_world  # noqa: F401


_GENERATION = 1
_SNAPSHOT_ID = "sha256:" + "a" * 64


def _end():
    return time.monotonic() + 30.0


def _row(bundle, plan, root):
    identity = root.stat()
    return inventory.ApprovedServingOwner(
        chunk_id=bundle.target.chunk_id, job_id=plan.job_id,
        plan_sha256=sha256(plan.plan_bytes).hexdigest(), plan_bytes=plan.plan_bytes,
        bundle=bundle, model=job_fixture.MODEL_ROUTE, output_reserve=command_fixture.RESERVE,
        journal_root=str(root), journal_identity=(identity.st_dev, identity.st_ino),
    )


def _selected_rows(world, end):
    d = world["d"]
    approved = []
    for name in ("a", "c"):
        _, plan, root, *_ = d["handles"][name]
        target = d["targets"][name]
        # The synthetic producer's known published bundle is the fixture approval source.
        published = next(row for row in d["wire_rows"] if row.chunk_id == target.chunk_id)
        with bundle_inputs.verified_bundle_inputs(
            str(d["store_root"]), str(d["derived_root"]), published.bundle_container_id,
            target.chunk_id, grants=GRANTS_OK, restrictions=None, end=end,
        ) as verified:
            assert verified.target == target
            approved.append(_row(verified, plan, root))
    return tuple(approved)


def _prepare(rows, *, snapshot_id=_SNAPSHOT_ID, generation=_GENERATION, end=None, **options):
    defaults = dict(grants=GRANTS_OK, restrictions=None, template_id=TEMPLATE_ID,
                    policy=job_fixture.POLICY, runtime=None)
    return inventory.prepare_serving_owner_inventory(
        snapshot_id, generation, rows, end=_end() if end is None else end, **(defaults | options),
    )


def _observe(world, result, root=None):
    d = world["d"]
    return selection.observe_selected_enriched_startup_source_view(
        result.end, result.snapshot_id, result.generation,
        d["store"], d["derived"], str(world["root"] if root is None else root), world["encoder"],
        owners=result.owners, grants=GRANTS_OK, restrictions=None, template_id=TEMPLATE_ID,
        policy=job_fixture.POLICY, policy_observation=lambda: job_fixture.POLICY,
    )


def _journal_evidence(world):
    d = world["d"]
    return {
        name: _durable_evidence(handle[2], handle[1].plan_bytes, d["derived"])
        for name, handle in d["handles"].items()
    }


def _annotation_calls(world):
    return tuple(handle[5].count("/v1/responses") for handle in world["d"]["handles"].values())


def _selected_membership(staged):
    core = json.loads(staged.core_bytes)
    return json.loads(dict(staged.files)[core["membership_path"]])


def test_approved_owners_reach_actual_selected_startup(
    startup_selected_world, monkeypatch,  # noqa: F811
):
    world = startup_selected_world
    before_evidence = _journal_evidence(world)
    before_calls = _annotation_calls(world)
    before_tree = startup_fixture.tree(world["root"])
    measured = _count_selection(monkeypatch)
    encodes = startup_fixture._count_encode(monkeypatch)
    end = _end()
    rows = _selected_rows(world, end)
    checked_jobs = []
    real_complete = jobs.AnnotationJournal.verify_complete

    def verify_complete(journal, plan_bytes):
        checked_jobs.append((journal.root, plan_bytes))
        return real_complete(journal, plan_bytes)

    monkeypatch.setattr(jobs.AnnotationJournal, "verify_complete", verify_complete)
    result = _prepare(rows, snapshot_id=world["final_id"], end=end)
    assert type(result) is inventory.ServingOwnerInventory
    assert result.snapshot_id == world["final_id"] and result.generation == _GENERATION
    assert result.end is end and type(result.owners) is tuple
    with pytest.raises(FrozenInstanceError):
        result.end = end + 1.0
    assert measured == checked_jobs == []
    assert len(result.owners) == 2
    for supplied, actual in zip(rows, result.owners, strict=True):
        assert type(actual) is OwnerDeclaration and actual.chunk_id == supplied.chunk_id
        assert actual.journal_root == Path(supplied.journal_root)
        assert actual.plan_bytes is supplied.plan_bytes
        assert actual.builder._registry is supplied.bundle.registry
        assert actual.builder._grants is supplied.bundle.grants is GRANTS_OK
        assert actual.builder._restrictions is None
        assert actual.builder is not next(h[0] for h in world["d"]["handles"].values()
                                         if h[1].job_id == supplied.job_id)

    snapshot = _observe(world, result)
    assert type(snapshot) is selection.StartupSelectionSourceView
    assert snapshot.snapshot_id == result.snapshot_id and snapshot.generation == result.generation
    membership = _selected_membership(world["staged"])
    assert len(membership["entries"]) == len(snapshot.revisions) == 3
    assert sum(not entry["ordinals"] for entry in membership["entries"]) == 1
    assert snapshot.revisions == tuple((entry["revision_id"], fingerprint({
        "kind": "embedding-source-scope-v1", "scope": entry["scope"],
    })[7:]) for entry in membership["entries"])
    by_chunk = {value.chunk_id: value for value in rows}
    by_job = {envelope["events"][-1]["state"]["job_id"]: payload
              for envelope, payload in before_evidence.values()}
    ordered = [by_chunk[r.chunk_id] for r in world["d"]["wire_rows"]]
    assert checked_jobs == [(Path(row.journal_root), row.plan_bytes) for row in ordered]
    for ordinal, (row, reference) in enumerate(zip(ordered, membership["owner_references"],
                                                  strict=True)):
        assert reference == dict(ordinal=ordinal, job_id=row.job_id,
                                 plan_sha256=row.plan_sha256,
                                 member_sha256=sha256(by_job[row.job_id]).hexdigest())
    assert [kind for kind, _, _ in measured] == ["pointer", "load", "pointer"]
    assert all(phase_end is end and value == world["pointer"]
               for _, phase_end, value in measured)
    assert not encodes and _annotation_calls(world) == before_calls
    assert _journal_evidence(world) == before_evidence
    assert startup_fixture.tree(world["root"]) == before_tree


def _count_selection(monkeypatch):
    observed = []
    real_load = selection._Operation.load
    real_pointer = selection._Operation.pointer

    def load(op, originals, derived, pointer):
        observed.append(("load", op.end, pointer.pointer_bytes))
        return real_load(op, originals, derived, pointer)

    def pointer(op):
        result = real_pointer(op)
        observed.append(("pointer", op.end, result.pointer_bytes))
        return result

    monkeypatch.setattr(selection._Operation, "load", load)
    monkeypatch.setattr(selection._Operation, "pointer", pointer)
    return observed


def _extra_row(world, existing, end):
    d = world["d"]
    rowless = next(entry for entry in _selected_membership(world["staged"])["entries"]
                   if not entry["ordinals"])
    bundle_id = rowless["bundle_container_id"]
    bundle = load_bundle(d["store"], d["derived"], bundle_id)
    target = bundle.chunks[0]
    with bundle_inputs.verified_bundle_inputs(
        str(d["store_root"]), str(d["derived_root"]), bundle_id, target.chunk_id,
        grants=GRANTS_OK, restrictions=None, end=end,
    ) as verified:
        builder = make_builder(verified.registry, grants=GRANTS_OK, model=existing.model)
        request = builder.build_request(
            verified.revision.revision_id, verified.dependency.extraction_id,
            verified.blocks, verified.target,
        )
        plan = job_plan.build_job_plan(request, verified.target, template_id=TEMPLATE_ID,
                                       policy=job_fixture.POLICY)
        return _row(verified, plan, Path(existing.journal_root))


def _unused(*args, **kwargs):
    pytest.fail("bounded refusal reached subsequent owner work")


@pytest.mark.parametrize("case", ["missing", "extra"])
def test_selected_loader_rejects_nonmatching_owner_coverage(
    startup_selected_world, monkeypatch, case,  # noqa: F811
):
    world = startup_selected_world
    before = _journal_evidence(world)
    calls = _annotation_calls(world)
    end = _end()
    rows = _selected_rows(world, end)
    changed = rows[:1] if case == "missing" else rows + (_extra_row(world, rows[0], end),)
    result = _prepare(changed, snapshot_id=world["final_id"], end=end)
    assert len(result.owners) == (1 if case == "missing" else 3)
    measured = _count_selection(monkeypatch)
    monkeypatch.setattr(jobs.AnnotationJournal, "verify_complete", _unused)
    with pytest.raises(selection.SelectionError):
        _observe(world, result)
    assert [kind for kind, _, _ in measured] == ["pointer", "load"]
    assert _annotation_calls(world) == calls and _journal_evidence(world) == before


def test_selected_loader_refuses_malformed_current_member_evidence(
    startup_selected_world, tmp_path, monkeypatch,  # noqa: F811
):
    world = startup_selected_world
    before = _journal_evidence(world)
    calls = _annotation_calls(world)
    # This owned fault fixture alters only the selected membership reference.
    staged = world["staged"]
    core = json.loads(staged.core_bytes)
    payloads = dict(staged.files)
    members = _selected_membership(staged)
    reference = members["owner_references"][0]
    reference["member_sha256"] = "0" * 64
    payloads[core["membership_path"]] = enc(members)
    changed = final_core_of(rehash(core, payloads.items()))
    root, _, snapshot_id = materialize(tmp_path, "changed-member-view", changed, payloads.items())
    pointer = selection._encode_pointer(selection._ENRICHED_KIND, _GENERATION, snapshot_id)
    startup_fixture._write_pointer(root, pointer)
    end = _end()
    result = _prepare(_selected_rows(world, end), snapshot_id=snapshot_id, end=end)
    observations = []
    real_partition = enriched.load_verified_enriched_partition

    def verify(*args, **kwargs):
        verified = real_partition(*args, **kwargs)
        observations.extend(verified.owner_evidence)
        return verified

    monkeypatch.setattr(enriched, "load_verified_enriched_partition", verify)
    measured = _count_selection(monkeypatch)
    with pytest.raises(selection.SelectionError):
        _observe(world, result, root)
    assert [kind for kind, _, _ in measured] == ["pointer", "load"]
    assert len(observations) == 2
    first = observations[0]
    assert (first.job_id, first.plan_sha256) == (reference["job_id"], reference["plan_sha256"])
    assert first.accepted_member_sha256 != reference["member_sha256"]
    assert _annotation_calls(world) == calls and _journal_evidence(world) == before


@pytest.fixture
def approved_job(tmp_path):
    bundle, _, plan, *_ = command_fixture._admitted(tmp_path)
    return _row(bundle, plan, job_fixture._journal_root(tmp_path, "approved-owner"))


def _refused(rows, **kwargs):
    with pytest.raises(inventory.ServingOwnerInventoryError) as caught:
        _prepare(rows, **({"grants": command_fixture.GRANTS_OK} | kwargs))
    assert caught.value.args == ("private serving owner inventory refused",)
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_closed_inventory_inputs_refuse_before_roots_or_rebuild(approved_job, monkeypatch):
    row = approved_job
    wrong_target = replace(row.bundle, target=row.bundle.target.model_copy(
        update={"chunk_id": "sha256:" + "b" * 64}))
    noncanonical = row.plan_bytes + b"\n"
    monkeypatch.setattr(inventory.directory, "_root", _unused)
    monkeypatch.setattr(inventory.command_builder, "rebuild_command", _unused)
    for rows in (
        (), [row], (row, row), (row,) * 129,
        (replace(row, bundle=wrong_target),), (replace(row, bundle=object()),),
        (replace(row, job_id="sha256:" + "f" * 64),), (replace(row, plan_sha256="f" * 64),),
        (replace(row, plan_bytes=noncanonical, plan_sha256=sha256(noncanonical).hexdigest()),),
        (replace(row, journal_identity=(True, 1)),),
        (replace(row, journal_root=row.journal_root + "/.."),),
        (replace(row, output_reserve=False),), (replace(row, model=object()),),
    ):
        _refused(rows)
    for kwargs in (
        {"snapshot_id": "foreign"}, {"generation": True}, {"policy": job_fixture.POLICY_OTHER},
        {"runtime": command_fixture.RUNTIME}, {"template_id": "synthetic-other-template"},
        {"end": time.monotonic()}, {"end": float("inf")}, {"end": time.monotonic() + 121.0},
    ):
        _refused((row,), **kwargs)


def test_actual_v3_plan_refuses_before_v2_rebuild(tmp_path, monkeypatch):
    bundle, _, plan, *_ = section_fixture._section_admitted(tmp_path)
    row = _row(bundle, plan, job_fixture._journal_root(tmp_path, "section-owner"))
    assert jobs.make_section_spec(row.plan_bytes).job_id == row.job_id
    monkeypatch.setattr(inventory.directory, "_root", _unused)
    monkeypatch.setattr(inventory.command_builder, "rebuild_command", _unused)
    _refused((row,))


def test_aggregate_budgets_are_admitted_before_owner_work(
    startup_selected_world, monkeypatch,  # noqa: F811
):
    end = _end()
    first, second = rows = _selected_rows(startup_selected_world, end)
    monkeypatch.setattr(inventory.directory, "_root", _unused)
    monkeypatch.setattr(inventory.command_builder, "rebuild_command", _unused)
    monkeypatch.setattr(inventory, "_check_plans", _unused)
    assert inventory._MAX_PLAN_BYTES == 8_388_608
    assert inventory._MAX_BLOCK_CHARS == 33_554_432
    with monkeypatch.context() as bounds:
        bounds.setattr(inventory, "_MAX_PLAN_BYTES", max(len(row.plan_bytes) for row in rows))
        _refused(rows, end=end, grants=GRANTS_OK)
    with monkeypatch.context() as bounds:
        largest = max(sum(len(block.text) for block in row.bundle.blocks) for row in rows)
        bounds.setattr(inventory, "_MAX_BLOCK_CHARS", largest)
        _refused(rows, end=end, grants=GRANTS_OK)
    _refused((replace(first, bundle=second.bundle), second), end=end, grants=GRANTS_OK)


@pytest.mark.parametrize("case", ["historical-model-mismatch", "low-output-reserve"])
def test_reconstruction_refuses_independent_wrong_approval(approved_job, case):
    row = approved_job
    if case == "historical-model-mismatch":
        row = replace(row, model=row.model.model_copy(update={"revision": "other-approved-model"}))
    else:
        row = replace(row, output_reserve=1)
    _refused((row,))


@pytest.mark.parametrize("case", ["symlink-component", "observed-identity"])
def test_approved_root_admission_refuses_without_journal_access(approved_job, tmp_path,
                                                               monkeypatch, case):
    row = approved_job
    if case == "symlink-component":
        direct = tmp_path / "alternate-parent"
        direct.mkdir(mode=0o700)
        child = direct / "owned"
        child.mkdir(mode=0o700)
        linked = tmp_path / "linked-parent"
        linked.symlink_to(direct, target_is_directory=True)
        identity = child.stat()
        row = replace(row, journal_root=str(linked / child.name),
                      journal_identity=(identity.st_dev, identity.st_ino))
    else:
        row = replace(row, journal_identity=(row.journal_identity[0], row.journal_identity[1] + 1))
    monkeypatch.setattr(jobs.AnnotationJournal, "verify_complete", _unused)
    monkeypatch.setattr(inventory.command_builder, "rebuild_command", _unused)
    _refused((row,))
    assert not (Path(row.journal_root) / jobs.JOURNAL_DIR).exists()
    assert not (Path(row.journal_root) / "embedding_job_locks").exists()


def test_final_cutoff_withholds_reconstructed_tuple(approved_job, monkeypatch):
    real_rebuild = inventory.command_builder.rebuild_command
    end = _end()
    constructed = []

    def rebuild(*args, **kwargs):
        result = real_rebuild(*args, **kwargs)
        constructed.append(result)
        return result

    monkeypatch.setattr(inventory.command_builder, "rebuild_command", rebuild)
    monkeypatch.setattr(inventory, "monotonic", lambda: end if constructed else end - 1.0)
    _refused((approved_job,), end=end)
    assert len(constructed) == 1


def test_interrupted_root_walk_preserves_first_failure_and_closes(approved_job, monkeypatch):
    interrupt = KeyboardInterrupt("bounded approved-root inspection interruption")
    real_root = inventory.directory._root
    opened = []

    def interrupted(owner, path):
        opened.append((owner, real_root(owner, path)))
        raise interrupt

    monkeypatch.setattr(inventory.directory, "_root", interrupted)
    with pytest.raises(KeyboardInterrupt) as caught:
        _prepare((approved_job,), grants=command_fixture.GRANTS_OK)
    assert caught.value is interrupt
    (owner, _), = opened
    assert not owner.fds and not owner.unknown
