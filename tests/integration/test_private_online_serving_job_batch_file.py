"""One checked approved batch leaf through the real selected startup owner."""

from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
import socket
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input
from slaif_raggedized_helper import context_model_route
from slaif_raggedized_helper import cpu_embedding_worker
from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_job_batch_file as batch_file
from slaif_raggedized_helper import private_online_serving_job_inputs as job_inputs
from slaif_raggedized_helper import private_online_serving_policy_observation as observations
from slaif_raggedized_helper import private_online_serving_startup_store_lease as lease
from slaif_raggedized_helper import private_online_serving_status as status
from slaif_raggedized_helper import raw_snapshot_selection as selection
from slaif_raggedized_helper.schema import Capability, ModelIdentity
from slaif_raggedized_helper.source_admission import OriginalStore

from test_contextualization_command_input import _write_private
from test_contextualization_owned_reuse import POLICY
from test_private_evaluate_input_file import _assert_serving_release, _observe_serving_read
from test_private_online_serving_job_inputs import RESTRICTIONS, _prepare, _reference, _supply
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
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


CAP = 5 * 1024**2
UINT64_MAX = (1 << 64) - 1


def _wire(document):
    return json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def _document(references):
    return {"schema": 1, "jobs": [asdict(reference) | {
        "model": reference.model.model_dump(mode="json"),
    } for reference in references]}


def _leaf(tmp_path, raw, name="approved-job-batch.json"):
    return _write_private(tmp_path / "batch-input", name, raw)


def _expected(raw):
    return sha256(raw).hexdigest()


def _unexpected(*args, **kwargs):
    pytest.fail("bounded fixture reached an unrelated or later owner")


def _refuse(path, expected, end):
    with pytest.raises(batch_file.ServingJobBatchFileRefused) as caught:
        batch_file.read_approved_serving_job_batch(path, expected, end)
    assert caught.value.args == ("private serving job batch file refused",)
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert caught.value.__suppress_context__


def test_checked_batch_reaches_real_selected_startup(
    lease_world, tmp_path, declaration, app_data, monkeypatch,  # noqa: F811
):
    world = lease_world
    declaration.update(
        policy_root=str(policy_fixture._make_root(
            tmp_path / "policy-root", policy_fixture.GENERATION, policy_fixture._PAYLOAD,
        )),
        encoder_declaration=str(world["enc_path"]), expected_snapshot_id=world["final_id"],
        expected_generation=1,
    )
    app_data["serving_store_roots"]["snapshots"] = str(world["root"])
    # The fixture approval ordering is C then A. The selected order remains independent.
    named = tuple(_reference(world["d"], tmp_path, name) for name in ("c", "a"))
    approved = tuple(reference for reference, _ in named)
    batch_bytes = _wire(_document(approved))
    path = _leaf(tmp_path, batch_bytes)
    leaves = {Path(value): Path(value).read_bytes() for reference, plan_path in named
              for value in (reference.declaration_path, plan_path)}
    leaves[Path(path)] = batch_bytes
    journals = _journal_evidence(world)
    prior_calls = _annotation_calls(world)
    roots = (world["root"], world["d"]["store_root"], world["d"]["derived_root"])
    trees = [startup_fixture.tree(root) for root in roots]
    resources = _supply(tmp_path, declaration, app_data, world["d"])
    prepared = resources.prepared
    end = prepared.startup_end
    reads, phases = [], []
    real_decode = batch_file._decode

    with monkeypatch.context() as file_patch:
        file_state = _observe_serving_read(file_patch)

        def decode(raw):
            _assert_serving_release(file_state, end, leaf_opens=1)
            assert raw == batch_bytes
            phases.append("batch-release")
            return real_decode(raw)

        file_patch.setattr(batch_file, "_decode", decode)
        file_patch.setattr(checked_file, "read", _unexpected)
        references = batch_file.read_approved_serving_job_batch(path, _expected(batch_bytes), end)
        assert file_state.reads == [(len(batch_bytes), len(batch_bytes)), (1, 0)]
    assert type(references) is tuple and references == approved
    for actual, expected in zip(references, approved, strict=True):
        assert type(actual) is job_inputs.ApprovedServingJobInput
        assert type(actual.model) is ModelIdentity and actual.model == expected.model
        assert actual.journal_identity == expected.journal_identity
        assert actual.journal_root == expected.journal_root

    captures = {}
    originals, derived = _spy_existing_opens(monkeypatch, captures)
    _record_closes(monkeypatch, captures, phases)
    real_read = checked_file.read

    def read(kind, file_path, cutoff):
        assert cutoff is end
        if kind in ("declaration", "plan"):
            _assert_serving_release(file_state, end, leaf_opens=1)
            reads.append((kind, file_path))
            phases.append(kind)
        return real_read(kind, file_path, cutoff)

    monkeypatch.setattr(checked_file, "read", read)
    monkeypatch.setattr(context_model_route, "prepare_annotation_route", _unexpected)
    inventory = _prepare(prepared, references)
    assert inventory.end is end
    assert (inventory.snapshot_id, inventory.generation) == (world["final_id"], 1)
    assert [row.chunk_id for row in inventory.owners] == [ref.chunk_id for ref in references]
    assert reads == [item for ref, plan_path in named
                     for item in (("declaration", ref.declaration_path), ("plan", plan_path))]
    assert phases == ["batch-release"] + ["declaration", "plan", "derived", "original"] * 2
    phases.clear()
    views = resources.startup_resources
    resident, pair = views.resources.resident, views.resources.pair
    policy_fixture._spy_reader(
        resources.reader, capture_action=lambda _: phases.append("capture"),
        read_action=lambda _: phases.append("policy"),
    )
    real_load = selection._Operation.load
    real_confirm = selection._confirm_selected_enriched_startup_pointer
    real_verify = jobs.AnnotationJournal.verify_complete
    completed = []

    def load(operation, original, retained, pointer):
        assert operation.end is end and original is pair.original and retained is pair.derived
        assert (pointer.snapshot_id, pointer.generation) == (
            inventory.snapshot_id, inventory.generation,
        )
        phases.append("load")
        return real_load(operation, original, retained, pointer)

    def confirm(cutoff, snapshot_id, generation, store_root):
        assert cutoff is end and store_root is prepared.store_root
        assert (snapshot_id, generation) == (inventory.snapshot_id, inventory.generation)
        assert all(owner._closed and not owner._owner.fds for owner in captures.values())
        phases.append("pointer")
        return real_confirm(cutoff, snapshot_id, generation, store_root)

    def verify(journal, plan_bytes):
        result = real_verify(journal, plan_bytes)
        completed.append((journal.root, _expected(plan_bytes)))
        return result

    monkeypatch.setattr(selection._Operation, "load", load)
    monkeypatch.setattr(selection, "_confirm_selected_enriched_startup_pointer", confirm)
    monkeypatch.setattr(jobs.AnnotationJournal, "verify_complete", verify)
    try:
        assert resident.acquire() is resident and resident.end is pair.end is end
        result = lease._lease_startup_source_bindings(
            pair, prepared.roots.originals, prepared.roots.derived, resources.reader,
            inventory.snapshot_id, inventory.generation, prepared.store_root, resident.encoder,
            options=lease._StartupSourceBindingOptions(views.aggregate_read_cap),
            owners=inventory.owners, grants=GRANTS_OK, restrictions=RESTRICTIONS,
            template_id=TEMPLATE_ID, policy=POLICY, policy_observation=lambda: POLICY,
        )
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
        assert len(originals) == len(derived) == 3
        assert all(root is prepared.roots.originals and cutoff is end for root, cutoff in originals)
        assert all(root is prepared.roots.derived and cutoff is end for root, cutoff in derived)
        assert resident.encoder._state == "open"
    finally:
        resident.release()
    assert resident.encoder._state == "closed"
    by_chunk = {value.chunk_id: value for value in references}
    by_job = {envelope["events"][-1]["state"]["job_id"]: payload
              for envelope, payload in journals.values()}
    ordered = [by_chunk[row.chunk_id] for row in world["d"]["wire_rows"]]
    assert completed == [(Path(ref.journal_root), ref.plan_sha256) for ref in ordered]
    assert _selected_membership(world["staged"])["owner_references"] == [
        dict(ordinal=ordinal, job_id=ref.job_id, plan_sha256=ref.plan_sha256,
             member_sha256=_expected(by_job[ref.job_id]))
        for ordinal, ref in enumerate(ordered)
    ]
    assert {leaf: leaf.read_bytes() for leaf in leaves} == leaves
    assert _journal_evidence(world) == journals and _annotation_calls(world) == prior_calls
    assert [startup_fixture.tree(root) for root in roots] == trees


def _synthetic_row(index):
    digest = f"{index + 1:064x}"
    return dict(
        declaration_path=f"/synthetic/jobs/{index}/declaration.json",
        job_id="sha256:" + digest,
        chunk_id="sha256:" + digest,
        bundle_id=digest,
        plan_sha256=digest,
        journal_root=f"/synthetic/journals/{index}",
        journal_identity=[0, index + 1],
        model=dict(name="fixture", adapter=None, revision=None,
                   declared_capabilities=["json_mode"]),
        output_reserve=256,
    )


def _long_path(prefix, index):
    # The ordinary ASCII-escaper uses two surrogate escapes for each astral scalar.
    components = [f"{index:03d}" + prefix * 63] * 16
    return "/" + "/".join(components)


def test_full_128_row_regular_file_preserves_path_model_and_integer_limits(tmp_path, monkeypatch):
    model = dict(name="🟢" * 256, adapter="🔷" * 256, revision="🟠" * 256,
                 declared_capabilities=[capability.value for capability in Capability])
    rows = [_synthetic_row(index) | dict(
        declaration_path=_long_path("🟩", index), journal_root=_long_path("🟦", index), model=model,
        journal_identity=[UINT64_MAX, UINT64_MAX - index], output_reserve=UINT64_MAX,
    ) for index in range(128)]
    assert all(len(row[key].encode("utf-8")) == 4096 for row in rows
               for key in ("declaration_path", "journal_root"))
    payload = _wire({"schema": 1, "jobs": rows})
    assert 4 * 1024**2 < len(payload) < CAP
    path = _leaf(tmp_path, payload)
    end = time.monotonic() + 15.0
    observed = _observe_serving_read(monkeypatch)
    monkeypatch.setattr(checked_file, "read", _unexpected)
    monkeypatch.setattr(context_command_input, "load_command_input", _unexpected)
    monkeypatch.setattr(OriginalStore, "_open_existing", _unexpected)
    monkeypatch.setattr(derived_store.Store, "_open_existing", _unexpected)
    monkeypatch.setattr(jobs.AnnotationJournal, "verify_complete", _unexpected)
    monkeypatch.setattr(socket, "create_connection", _unexpected)
    monkeypatch.setattr(cpu_embedding_worker, "_argv", _unexpected)

    result = batch_file.read_approved_serving_job_batch(path, _expected(payload), end)

    _assert_serving_release(observed, end, leaf_opens=1)
    assert sum(count for _, count in observed.reads) == len(payload)
    assert observed.reads[-1] == (1, 0)
    assert type(result) is tuple and len(result) == 128
    for approved, row in zip(result, rows, strict=True):
        assert type(approved.model) is ModelIdentity
        assert approved.model.declared_capabilities == frozenset(Capability)
        assert approved.model.model_dump() == {
            **model, "declared_capabilities": frozenset(Capability),
        }
        actual = asdict(approved)
        actual.update(model=model, journal_identity=list(approved.journal_identity))
        assert actual == row


@pytest.mark.parametrize("case", ["at-cap", "over-cap", "changed-leaf"])
def test_checked_physical_leaf_withholds_unusable_bytes(tmp_path, monkeypatch, case):
    raw = _wire({"schema": 1, "jobs": [_synthetic_row(0)]})
    if case in ("at-cap", "over-cap"):
        raw = raw.ljust(CAP + (case == "over-cap"))
    path = _leaf(tmp_path, raw)
    leaf = Path(path)
    end = time.monotonic() + 15.0
    observed = _observe_serving_read(monkeypatch)
    linked_identities = []
    if case == "changed-leaf":
        replacement = _leaf(tmp_path, raw, "other-job-batch.json")
        real_stat = os.stat

        def linked(name, *args, **kwargs):
            is_leaf = name == leaf.name and kwargs.get("follow_symlinks") is False
            if is_leaf and linked_identities:
                os.replace(replacement, leaf)
            result = real_stat(name, *args, **kwargs)
            if is_leaf:
                linked_identities.append((result.st_dev, result.st_ino))
            return result

        monkeypatch.setattr(os, "stat", linked)
    if case == "at-cap":
        result = batch_file.read_approved_serving_job_batch(path, _expected(raw), end)
        assert len(result) == 1
        assert sum(count for _, count in observed.reads) == CAP
    else:
        monkeypatch.setattr(batch_file, "_decode", _unexpected)
        _refuse(path, _expected(raw), end)
    _assert_serving_release(observed, end, leaf_opens=0 if case == "over-cap" else 1)
    if case == "changed-leaf":
        assert len(linked_identities) == 2 and linked_identities[0] != linked_identities[1]
        assert observed.reads == [(len(raw), len(raw)), (1, 0)]
    elif case == "over-cap":
        assert observed.reads == []


@pytest.mark.parametrize("case", ["wrong-digest", "invalid-digest", "expired", "wide"])
def test_digest_and_initial_cutoff_control_the_next_stage(tmp_path, monkeypatch, case):
    raw = _wire({"schema": 1, "jobs": [_synthetic_row(0)]})
    path = _leaf(tmp_path, raw)
    expected = _expected(raw)
    remaining = 10.0
    if case == "wrong-digest":
        expected = "0" * 64
    elif case == "invalid-digest":
        expected = "x" * 64
    elif case == "expired":
        remaining = 0.0
    else:
        remaining = 31.0
    end = time.monotonic() + remaining
    observed = _observe_serving_read(monkeypatch)
    monkeypatch.setattr(batch_file, "_decode", _unexpected)
    _refuse(path, expected, end)
    if case == "wrong-digest":
        _assert_serving_release(observed, end, leaf_opens=1)
    else:
        assert observed.opens == observed.reads == observed.closes == []


@pytest.mark.parametrize("case", [
    "malformed-utf8", "duplicate-decoded-key", "unknown-top", "bool-version", "empty",
    "many", "wrong-array", "incomplete-row", "unknown-row", "duplicate-row", "journal-pin",
    "bad-reference", "bad-model", "bad-capability", "duplicate-capability", "surrogate-model",
    "reserve-large", "journal-large", "bool-device", "negative-reserve", "float", "constant",
    "deep", "wide",
])
def test_closed_batch_shape_withholds_all_rows(tmp_path, monkeypatch, case):
    row = _synthetic_row(0)
    document = {"schema": 1, "jobs": [row]}
    if case == "unknown-top":
        document["extra"] = True
    elif case == "bool-version":
        document["schema"] = True
    elif case == "empty":
        document["jobs"] = []
    elif case == "many":
        document["jobs"] = [_synthetic_row(index) for index in range(129)]
    elif case == "wrong-array":
        document["jobs"] = {"row": row}
    elif case == "incomplete-row":
        del row["job_id"]
    elif case == "unknown-row":
        row["other"] = 1
    elif case == "duplicate-row":
        document["jobs"].append(dict(row))
    elif case == "journal-pin":
        document["jobs"].append(_synthetic_row(1) | {"journal_root": row["journal_root"]})
    elif case == "bad-reference":
        row["declaration_path"] = "relative.json"
    elif case == "bad-model":
        del row["model"]["declared_capabilities"]
    elif case == "bad-capability":
        row["model"]["declared_capabilities"] = ["unlisted_fixture_mode"]
    elif case == "duplicate-capability":
        row["model"]["declared_capabilities"] = ["text", "text"]
    elif case == "surrogate-model":
        row["model"]["name"] = "\udfff"
    elif case == "reserve-large":
        row["output_reserve"] = UINT64_MAX + 1
    elif case == "journal-large":
        row["journal_identity"][1] = 10**50
    elif case == "bool-device":
        row["journal_identity"][0] = True
    elif case == "negative-reserve":
        row["output_reserve"] = -1
    elif case == "float":
        row["output_reserve"] = 1.0
    elif case == "constant":
        row["output_reserve"] = float("nan")
    elif case == "deep":
        row["model"]["declared_capabilities"] = [["text"]]
    elif case == "wide":
        document["jobs"] = [None] * 5000
    raw = _wire(document)
    if case == "malformed-utf8":
        raw += b"\x80"
    elif case == "duplicate-decoded-key":
        raw = b'{"sch\\u0065ma":1,' + raw[1:]
    if case in ("deep", "wide"):
        monkeypatch.setattr(batch_file, "json", SimpleNamespace(loads=_unexpected))
    path = _leaf(tmp_path, raw)
    _refuse(path, _expected(raw), time.monotonic() + 10.0)


class _Interruption(BaseException):
    """Finite synthetic interruption of one checked phase."""


def _assert_cleared_loader(error):
    loader = batch_file.read_approved_serving_job_batch.__code__
    found = []
    trace = error.__traceback__
    while trace is not None:
        if trace.tb_frame.f_code is loader:
            found.append(trace.tb_frame)
        trace = trace.tb_next
    assert len(found) == 1
    retained = found[0].f_locals
    assert retained["path"] is retained["expected_sha256"] is None
    assert retained["raw"] is retained["result"] is None


@pytest.mark.parametrize("case", ["late", "ordinary-fault", "interruption"])
def test_final_cutoff_and_interruption_keep_file_released(tmp_path, monkeypatch, case):
    raw = _wire({"schema": 1, "jobs": [_synthetic_row(0)]})
    path = _leaf(tmp_path, raw)
    end = time.monotonic() + 10.0
    observed = _observe_serving_read(monkeypatch)
    original_admission = job_inputs._admit_references
    admitted = []
    interruption = _Interruption("bounded clock interruption")

    def admit(rows):
        _assert_serving_release(observed, end, leaf_opens=1)
        original_admission(rows)
        admitted.append(rows)

    def clock():
        assert len(admitted) == 1
        if case == "interruption":
            raise interruption
        if case == "ordinary-fault":
            raise OSError("bounded ordinary clock fault")
        return end

    monkeypatch.setattr(job_inputs, "_admit_references", admit)
    monkeypatch.setattr(batch_file, "monotonic", clock)
    expected_error = (
        _Interruption if case == "interruption" else batch_file.ServingJobBatchFileRefused
    )
    with pytest.raises(expected_error) as caught:
        batch_file.read_approved_serving_job_batch(path, _expected(raw), end)
    if case == "interruption":
        assert caught.value is interruption
    assert caught.value.__cause__ is caught.value.__context__ is None
    _assert_cleared_loader(caught.value)
    _assert_serving_release(observed, end, leaf_opens=1)


def test_physical_read_and_cleanup_keep_first_interruption(tmp_path, monkeypatch):
    raw = _wire({"schema": 1, "jobs": [_synthetic_row(0)]})
    path = _leaf(tmp_path, raw)
    end = time.monotonic() + 10.0
    observed = _observe_serving_read(monkeypatch)
    owner_factory = checked_file._Owner
    first, later = _Interruption("first read"), _Interruption("later cleanup")

    def owner():
        record = owner_factory()
        cleanup = record.cleanup

        def cleanup_after_release():
            assert cleanup() is None
            assert not record.fds and not record.unknown
            return later

        record.cleanup = cleanup_after_release
        return record

    def read(_fd, _size, cutoff):
        assert cutoff is end
        raise first

    monkeypatch.setattr(checked_file, "_Owner", owner)
    monkeypatch.setattr(checked_file, "_bounded_read", read)
    monkeypatch.setattr(batch_file, "_decode", _unexpected)
    with pytest.raises(_Interruption) as caught:
        batch_file.read_approved_serving_job_batch(path, _expected(raw), end)
    assert caught.value is first
    _assert_cleared_loader(caught.value)
    _assert_serving_release(observed, end, leaf_opens=1)
