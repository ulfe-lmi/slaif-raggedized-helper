"""Approved whole-parent job declarations through real selected serving startup."""

from contextlib import contextmanager
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_bundle_inputs as bundles
from slaif_raggedized_helper import context_command_input as commands
from slaif_raggedized_helper import context_model_route
from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_job_inputs as adapter
from slaif_raggedized_helper import private_online_serving_operator_resources as supply
from slaif_raggedized_helper import private_online_serving_owner_inventory as inventory
from slaif_raggedized_helper import private_online_serving_policy_observation as observations
from slaif_raggedized_helper import private_online_serving_startup_store_lease as lease
from slaif_raggedized_helper import private_online_serving_status as status
from slaif_raggedized_helper import provenance_records as provenance
from slaif_raggedized_helper import raw_snapshot_selection as selection
from slaif_raggedized_helper.source_admission import OriginalStore

from test_contextualization_command_builder import RESERVE
from test_contextualization_command_input import (
    _declaration_bytes,
    _declaration_doc,
    _write_private,
)
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
from test_private_online_serving_operator_resources import _write_files
from test_private_online_serving_owner_inventory import (
    GRANTS_OK,
    TEMPLATE_ID,
    _annotation_calls,
    _journal_evidence,
    _selected_membership,
)
from test_private_online_serving_startup_store_lease import (
    _record_closes,
    _spy_existing_opens,
    dual,  # noqa: F401
    lease_world,  # noqa: F401
)
import test_private_online_startup_snapshot_identity as startup_fixture
import test_private_online_startup_snapshot_policy as policy_fixture


RESTRICTIONS = provenance.Restrictions(schema_version=1, corpora=("ctx",))


def _reference(d, tmp_path, name):
    _, plan, root, *_ = d["handles"][name]
    target = d["targets"][name]
    published = next(row for row in d["wire_rows"] if row.chunk_id == target.chunk_id)
    return _write_reference(tmp_path, name, plan, target.chunk_id, published.bundle_container_id,
                            root, GRANTS_OK, RESTRICTIONS)


def _write_reference(tmp_path, name, plan, chunk_id, bundle_id, root, grants, restrictions):
    files = tmp_path / ("job-" + name)
    plan_path = _write_private(files, "plan.json", plan.plan_bytes)
    # The old job path roles are deliberately distinct from current serving roots.
    legacy = tmp_path / ("legacy-" + name)
    declared_grants = grants.model_dump(mode="json")
    declared_grants["labels"].reverse()
    document = _declaration_doc(
        config=str(legacy / "config.json"),
        paths=dict(original=str(legacy / "original"), bundle=str(legacy / "bundle"),
                   output=str(legacy / "output"), journal=str(root), plan=plan_path),
        bundle=bundle_id,
        parent_view=json.loads(plan.plan_bytes)["parent_view_fingerprint"],
        target=chunk_id, policy=POLICY, grants=declared_grants,
        restrictions=restrictions.model_dump(mode="json"),
    )
    declaration_path = _write_private(files, "declaration.json", _declaration_bytes(document))
    identity = root.stat()
    reference = adapter.ApprovedServingJobInput(
        declaration_path, plan.job_id, chunk_id, bundle_id,
        sha256(plan.plan_bytes).hexdigest(), MODEL_ROUTE, RESERVE,
        str(root), (identity.st_dev, identity.st_ino),
    )
    return reference, plan_path


def _supply(tmp_path, declaration_data, application_data, d):
    application_data["serving_store_roots"].update(
        originals=str(d["store_root"]), derived=str(d["derived_root"]),
    )
    paths = _write_files(tmp_path / "approved", declaration_data, application_data)
    return supply.prepare_serving_operator_resources(*paths, startup_end=time.monotonic() + 28.0)


def _prepare(prepared, refs):
    return adapter.prepare_serving_job_inventory(
        prepared, refs, grants=GRANTS_OK, restrictions=RESTRICTIONS,
        template_id=TEMPLATE_ID, policy=POLICY, runtime=None,
    )


def _unexpected(*args, **kwargs):
    pytest.fail("bounded fixture reached a later or unrelated owner")


def _refused(prepared, refs):
    with pytest.raises(adapter.ServingJobInputsRefused) as caught:
        _prepare(prepared, refs)
    assert caught.value.args == ("private serving job inputs refused",)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("case", ["selected", "wrong-generation", "missing-owner"])
def test_approved_job_batch_reaches_real_selected_startup(
    case, lease_world, tmp_path, declaration, app_data, monkeypatch,  # noqa: F811
):
    world = lease_world
    declaration.update(
        policy_root=str(policy_fixture._make_root(
            tmp_path / "policy-root", policy_fixture.GENERATION, policy_fixture._PAYLOAD,
        )),
        encoder_declaration=str(world["enc_path"]), expected_snapshot_id=world["final_id"],
        expected_generation=2 if case == "wrong-generation" else 1,
    )
    app_data["serving_store_roots"]["snapshots"] = str(world["root"])
    named = tuple(_reference(world["d"], tmp_path, name) for name in ("a", "c"))
    if case == "missing-owner":
        named = named[:1]
    refs = tuple(reference for reference, _ in named)
    before = {path: Path(path).read_bytes() for reference, plan_path in named
              for path in (reference.declaration_path, plan_path)}
    before_journals = _journal_evidence(world)
    before_calls = _annotation_calls(world)
    protected_roots = (world["root"], world["d"]["store_root"], world["d"]["derived_root"])
    before_trees = [startup_fixture.tree(root) for root in protected_roots]
    resources = _supply(tmp_path, declaration, app_data, world["d"])
    prepared = resources.prepared
    end = prepared.startup_end
    captures, phases, seen_bundles, seen_inventories = {}, [], [], []
    originals, derived = _spy_existing_opens(monkeypatch, captures)
    _record_closes(monkeypatch, captures, phases)
    real_read = checked_file.read
    real_bundle = bundles.verified_bundle_inputs
    real_inventory = inventory.prepare_serving_owner_inventory
    reads = []

    def assert_released():
        for owner in captures.values():
            assert owner._closed and owner._owner.fds == set()

    def read(kind, path, cutoff):
        assert cutoff is end
        assert_released()
        if kind not in ("declaration", "plan"):
            return real_read(kind, path, cutoff)
        phases.append(kind)
        raw = real_read(kind, path, cutoff)
        assert raw == before[path]
        reads.append((kind, path, raw))
        return raw

    @contextmanager
    def checked_bundle(original_root, derived_root, bundle_id, chunk_id, **kwargs):
        assert original_root is prepared.roots.originals and derived_root is prepared.roots.derived
        index = len(seen_bundles)
        assert (bundle_id, chunk_id) == (refs[index].bundle_id, refs[index].chunk_id)
        assert kwargs["grants"] is GRANTS_OK and kwargs["restrictions"] is RESTRICTIONS
        assert kwargs["end"] is end
        assert "native_page_sha256" not in kwargs
        phases.append("bundle")
        with real_bundle(original_root, derived_root, bundle_id, chunk_id, **kwargs) as result:
            assert result.native_page is None
            yield result
        assert_released()
        seen_bundles.append(result)

    def prepare(snapshot_id, generation, rows, **kwargs):
        assert_released()
        assert (snapshot_id, generation) == (world["final_id"], declaration["expected_generation"])
        assert kwargs["grants"] is GRANTS_OK and kwargs["restrictions"] is RESTRICTIONS
        assert kwargs["end"] is end
        for index, (row, ref, verified) in enumerate(zip(rows, refs, seen_bundles, strict=True)):
            assert type(row) is inventory.ApprovedServingOwner
            assert row.bundle is verified and row.plan_bytes is reads[2 * index + 1][2]
            assert (row.chunk_id, row.job_id, row.plan_sha256) == (
                ref.chunk_id, ref.job_id, ref.plan_sha256,
            )
            assert (row.journal_root, row.journal_identity) == (
                ref.journal_root, ref.journal_identity,
            )
            assert row.model is ref.model and row.output_reserve == ref.output_reserve
        phases.append("inventory")
        result = real_inventory(snapshot_id, generation, rows, **kwargs)
        seen_inventories.append(result)
        return result

    monkeypatch.setattr(checked_file, "read", read)
    monkeypatch.setattr(bundles, "verified_bundle_inputs", checked_bundle)
    monkeypatch.setattr(inventory, "prepare_serving_owner_inventory", prepare)
    monkeypatch.setattr(context_model_route, "prepare_annotation_route", _unexpected)
    approved = _prepare(prepared, refs)
    assert len(seen_inventories) == 1 and approved is seen_inventories[0]
    assert type(approved) is inventory.ServingOwnerInventory and approved.end is end
    assert [(kind, path) for kind, path, _ in reads] == [
        item for ref, plan_path in named
        for item in (("declaration", ref.declaration_path), ("plan", plan_path))
    ]
    assert phases == ["declaration", "plan", "bundle", "derived", "original"] * len(refs) + [
        "inventory",
    ]
    phases.clear()
    opens = len(refs) + 1
    views = resources.startup_resources
    resident, pair = views.resources.resident, views.resources.pair
    policy_fixture._spy_reader(
        resources.reader, capture_action=lambda _: phases.append("capture"),
        read_action=lambda _: phases.append("policy"),
    )
    real_load = selection._Operation.load
    real_confirm = selection._confirm_selected_enriched_startup_pointer
    real_complete = jobs.AnnotationJournal.verify_complete
    checked_jobs = []

    def load(operation, original, derived_store, pointer):
        assert operation.end is end and original is pair.original and derived_store is pair.derived
        assert (pointer.snapshot_id, pointer.generation) == (
            approved.snapshot_id, approved.generation,
        )
        phases.append("load")
        return real_load(operation, original, derived_store, pointer)

    def confirm(cutoff, snapshot_id, generation, store_root):
        assert cutoff is end and store_root is prepared.store_root
        assert (snapshot_id, generation) == (approved.snapshot_id, approved.generation)
        assert_released()
        phases.append("pointer")
        return real_confirm(cutoff, snapshot_id, generation, store_root)

    def verify_complete(journal, plan_bytes):
        checked_jobs.append((journal.root, sha256(plan_bytes).hexdigest()))
        return real_complete(journal, plan_bytes)

    monkeypatch.setattr(selection._Operation, "load", load)
    monkeypatch.setattr(selection, "_confirm_selected_enriched_startup_pointer", confirm)
    monkeypatch.setattr(jobs.AnnotationJournal, "verify_complete", verify_complete)
    try:
        assert resident.acquire() is resident and resident.end is pair.end is end
        result = lease._lease_startup_source_bindings(
            pair, prepared.roots.originals, prepared.roots.derived, resources.reader,
            approved.snapshot_id, approved.generation, prepared.store_root,
            resident.encoder, options=lease._StartupSourceBindingOptions(views.aggregate_read_cap),
            owners=approved.owners, grants=GRANTS_OK, restrictions=RESTRICTIONS,
            template_id=TEMPLATE_ID, policy=POLICY, policy_observation=lambda: POLICY,
        )
        if case == "selected":
            assert type(result) is observations._StartupSourceBindingResult
            assert result.snapshot == status.SnapshotObservation(
                world["final_id"], policy_fixture.GENERATION, True,
            )
            core = json.loads(world["staged"].core_bytes)
            assert tuple(result.revision_bindings) == tuple(core["sources"]["active_revisions"])
            assert len(result.revision_bindings) == 3
            rowless = world["rowless_id"]
            assert result.revision_bindings[rowless].revision.revision_id == rowless
            assert phases == ["capture", "load", "derived", "original", "pointer", "policy"]
            by_chunk = {value.chunk_id: value for value in refs}
            by_job = {envelope["events"][-1]["state"]["job_id"]: payload
                      for envelope, payload in before_journals.values()}
            resources_in_order = [by_chunk[row.chunk_id] for row in world["d"]["wire_rows"]]
            assert checked_jobs == [(Path(ref.journal_root), ref.plan_sha256)
                                    for ref in resources_in_order]
            assert _selected_membership(world["staged"])["owner_references"] == [
                dict(ordinal=ordinal, job_id=ref.job_id, plan_sha256=ref.plan_sha256,
                     member_sha256=sha256(by_job[ref.job_id]).hexdigest())
                for ordinal, ref in enumerate(resources_in_order)
            ]
        else:
            assert type(result) is observations.PrivatePolicyObservationRefusal
            expected = ["capture"] + (["load"] if case == "missing-owner" else [])
            assert phases == expected + ["derived", "original"]
            assert checked_jobs == []
        assert len(originals) == len(derived) == opens
        assert all(root is prepared.roots.originals and cutoff is end for root, cutoff in originals)
        assert all(root is prepared.roots.derived and cutoff is end for root, cutoff in derived)
        assert_released()
        assert resident.encoder._state == "open"
    finally:
        resident.release()
    assert resident.encoder._state == "closed"
    assert all(Path(path).read_bytes() == raw for path, raw in before.items())
    assert _journal_evidence(world) == before_journals
    assert _annotation_calls(world) == before_calls
    assert [startup_fixture.tree(root) for root in protected_roots] == before_trees


@pytest.fixture
def approved_batch(dual, tmp_path, declaration, app_data):  # noqa: F811
    refs = tuple(_reference(dual, tmp_path, name)[0] for name in ("a", "c"))
    resources = _supply(tmp_path, declaration, app_data, dual)
    return resources.prepared, refs


@pytest.mark.parametrize("pin", [
    True, 123, b"a" * 64, "", "a" * 63, "a" * 65, "A" * 64,
    "sha256:" + "a" * 64, "a" * 64 + "\n",
])
def test_invalid_pin_is_refused_before_any_command_input(
    tmp_path, declaration, app_data, monkeypatch, pin,  # noqa: F811
):
    prepared = _supply(tmp_path, declaration, app_data, {
        "store_root": tmp_path / "original", "derived_root": tmp_path / "derived",
    }).prepared
    reference = adapter.ApprovedServingJobInput(
        str(tmp_path / "job.json"), "sha256:" + "a" * 64, "sha256:" + "b" * 64,
        "c" * 64, "d" * 64, MODEL_ROUTE, RESERVE, str(tmp_path / "journal"), (0, 1),
        native_page_sha256=pin,
    )
    monkeypatch.setattr(commands, "load_command_input", _unexpected)
    monkeypatch.setattr(bundles, "verified_bundle_inputs", _unexpected)
    _refused(prepared, (reference,))


@pytest.mark.parametrize("case", ["empty", "duplicate", "over-bound", "unknown", "expired", "wide"])
def test_closed_batch_and_original_end_precede_file_work(approved_batch, monkeypatch, case):
    prepared, refs = approved_batch
    if case == "empty":
        refs = ()
    elif case == "duplicate":
        refs = (refs[0], refs[0])
    elif case == "over-bound":
        refs *= inventory._MAX_ROWS
    elif case == "unknown":
        refs = list(refs)
    else:
        offset = 0.0 if case == "expired" else 31.0
        prepared = replace(prepared, startup_end=time.monotonic() + offset)
    monkeypatch.setattr(checked_file, "read", _unexpected)
    _refused(prepared, refs)


@pytest.mark.parametrize(("case", "expected_reads", "final_calls"), [
    ("invalid-declaration", ["declaration"], 0),
    ("bundle", ["declaration", "plan"], 0),
    ("missing-retained-bundle", ["declaration", "plan"], 0),
    ("target", ["declaration", "plan"], 0),
    ("plan", ["declaration", "plan"], 0),
    ("job", ["declaration", "plan"], 0),
    ("journal-path", ["declaration", "plan"], 0),
    ("scope", ["declaration", "plan"], 0),
    ("retained-root", ["declaration", "plan"], 0),
    ("unbound-roots", [], 0),
    ("journal-identity", ["declaration", "plan"] * 2, 1),
])
def test_changed_approval_withholds_the_batch(
    approved_batch, monkeypatch, tmp_path, case, expected_reads, final_calls,
    declaration, app_data,  # noqa: F811
):
    prepared, (first, second) = approved_batch
    declaration_path = Path(first.declaration_path)
    document = json.loads(declaration_path.read_bytes())
    if case == "invalid-declaration":
        document["schema"] = 2
    elif case in ("bundle", "missing-retained-bundle"):
        first = replace(first, bundle_id="f" * 64)
        if case == "missing-retained-bundle":
            document["bundle"] = first.bundle_id
    elif case == "target":
        first = replace(first, chunk_id="sha256:" + "f" * 64)
    elif case == "plan":
        first = replace(first, plan_sha256="f" * 64)
    elif case == "job":
        first = replace(first, job_id="sha256:" + "f" * 64)
    elif case == "journal-path":
        first = replace(first, journal_root=str(tmp_path / "other-journal"))
    elif case == "journal-identity":
        first = replace(first, journal_identity=(0, 1))
    elif case == "scope":
        document["restrictions"]["versions"] = []
    elif case == "retained-root":
        other = tmp_path / "other-app"
        other.mkdir(mode=0o700)
        prepared = _supply(other, declaration, app_data, {
            "store_root": prepared.roots.originals, "derived_root": other / "absent",
        }).prepared
    elif case == "unbound-roots":
        roots = prepared.roots.model_copy()
        assert roots == prepared.roots and roots is not prepared.roots
        prepared = replace(prepared, roots=roots)
        monkeypatch.setattr(OriginalStore, "_open_existing", _unexpected)
        monkeypatch.setattr(derived_store.Store, "_open_existing", _unexpected)
    declaration_path.write_bytes(_declaration_bytes(document))
    read_kinds, final = [], []
    real_read = checked_file.read
    real_inventory = inventory.prepare_serving_owner_inventory

    def read(kind, path, end):
        assert end is prepared.startup_end
        read_kinds.append(kind)
        return real_read(kind, path, end)

    def compose(*args, **kwargs):
        final.append(kwargs["end"])
        return real_inventory(*args, **kwargs)

    monkeypatch.setattr(checked_file, "read", read)
    monkeypatch.setattr(inventory, "prepare_serving_owner_inventory", compose)
    _refused(prepared, (first, second))
    assert read_kinds == expected_reads
    assert len(final) == final_calls


class _Interruption(BaseException):
    """Finite synthetic interruption of scoped store cleanup."""


@pytest.mark.parametrize("case", ["cutoff", "close-refusal", "close-interruption"])
def test_real_store_teardown_precedes_later_row_and_inventory(approved_batch, monkeypatch, case):
    prepared, refs = approved_batch
    end = prepared.startup_end
    captures, events, reads = {}, [], []
    _spy_existing_opens(monkeypatch, captures)
    close_original = OriginalStore.close
    close_derived = derived_store.Store.close
    real_read = checked_file.read
    first, later = _Interruption("first close"), _Interruption("second close")

    def read(kind, path, cutoff):
        assert cutoff is end
        reads.append(kind)
        return real_read(kind, path, cutoff)

    def derived_close(owner):
        close_derived(owner)
        if owner is not captures.get("derived"):
            return
        events.append("derived")
        if case == "close-refusal":
            raise OSError("synthetic close refusal")
        if case == "close-interruption":
            raise first

    def original_close(owner):
        close_original(owner)
        if owner is not captures.get("original"):
            return
        events.append("original")
        if case == "cutoff":
            monkeypatch.setattr(commands, "time", SimpleNamespace(monotonic=lambda: end))
        if case == "close-interruption":
            raise later

    monkeypatch.setattr(checked_file, "read", read)
    monkeypatch.setattr(derived_store.Store, "close", derived_close)
    monkeypatch.setattr(OriginalStore, "close", original_close)
    monkeypatch.setattr(inventory, "prepare_serving_owner_inventory", _unexpected)
    if case == "close-interruption":
        with pytest.raises(_Interruption) as caught:
            _prepare(prepared, refs)
        assert caught.value is first
    else:
        _refused(prepared, refs)
    assert reads == ["declaration", "plan"] and events == ["derived", "original"]
    assert all(owner._closed and owner._owner.fds == set() for owner in captures.values())


@pytest.mark.parametrize(("budget", "released_rows"), [("plans", 1), ("verified-text", 2)])
def test_aggregate_bound_precedes_retaining_a_later_row(
    approved_batch, monkeypatch, budget, released_rows,
):
    prepared, refs = approved_batch
    completed = []
    real_bundle = bundles.verified_bundle_inputs

    @contextmanager
    def checked_bundle(*args, **kwargs):
        with real_bundle(*args, **kwargs) as row:
            yield row
        completed.append(row.target.chunk_id)
        if len(completed) == 1 and budget == "verified-text":
            bound = sum(len(block.text) for block in row.blocks)
            monkeypatch.setattr(inventory, "_MAX_BLOCK_CHARS", bound)

    if budget == "plans":
        plan_path = json.loads(Path(refs[0].declaration_path).read_bytes())["paths"]["plan"]
        monkeypatch.setattr(inventory, "_MAX_PLAN_BYTES", Path(plan_path).stat().st_size)
    monkeypatch.setattr(bundles, "verified_bundle_inputs", checked_bundle)
    monkeypatch.setattr(inventory, "prepare_serving_owner_inventory", _unexpected)
    _refused(prepared, refs)
    assert completed == [row.chunk_id for row in refs[:released_rows]]


def test_final_cutoff_withholds_reconstructed_inventory(approved_batch, monkeypatch):
    prepared, refs = approved_batch
    end = prepared.startup_end
    built = []
    real_inventory = inventory.prepare_serving_owner_inventory

    def compose(*args, **kwargs):
        result = real_inventory(*args, **kwargs)
        assert result.end is end
        built.append(result)
        monkeypatch.setattr(commands, "time", SimpleNamespace(monotonic=lambda: end))
        return result

    monkeypatch.setattr(inventory, "prepare_serving_owner_inventory", compose)
    _refused(prepared, refs)
    assert len(built) == 1 and len(built[0].owners) == 2
