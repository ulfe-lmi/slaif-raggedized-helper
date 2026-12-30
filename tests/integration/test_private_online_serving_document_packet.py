"""Private packet round trips using disposable structured-text and PDF stores."""

from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import private_online_serving_document_job as document_job
from slaif_raggedized_helper import private_online_serving_document_packet as packet
from slaif_raggedized_helper.context_command_input import load_command_input
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.source_admission import OriginalStore
from test_contextualization_bundle_inputs import fd_count
from test_contextualization_command_input import _write_private
from test_contextualization_native_page_inputs import (
    authored_pdf,  # noqa: F401 - native fixture dependency
    pdf_stores,  # noqa: F401 - native fixture dependency
    pinned_pdf,  # noqa: F401 - independent native page comparison
)
from test_private_native_annotation_journey import native_document  # noqa: F401
from test_private_online_serving_document_annotation import (
    _inventory,
    document,  # noqa: F401 - structured-text fixture
    text_input,  # noqa: F401 - structured-text fixture dependency
)


@pytest.fixture
def paths(tmp_path):
    return {
        "declaration_path": str(tmp_path / "packet" / "declaration.json"),
        "plan_path": str(tmp_path / "packet" / "plan.json"),
        "config_path": str(tmp_path / "operator" / "config.json"),
        "output_root": str(tmp_path / "output"),
    }


def _prepare(case, paths, **overrides):
    args, _, _, approval = case
    options = dict(paths, approval=approval, end=time.monotonic() + 20.0)
    return packet.prepare_serving_document_packet(*args, **(options | overrides))


def _unexpected(*_args, **_kwargs):
    pytest.fail("the test reached an unavailable preparation phase")


def _refused(case, paths, **overrides):
    descriptors = fd_count()
    with pytest.raises(packet.ServingDocumentPacketRefused) as refused:
        _prepare(case, paths, **overrides)
    assert refused.value.args == ("private serving document packet refused",)
    assert refused.value.__cause__ is None and refused.value.__context__ is None
    assert fd_count() == descriptors
    assert not Path(paths["declaration_path"]).exists()
    assert not Path(paths["plan_path"]).exists()


@pytest.mark.parametrize("medium", ["structured_text", "native_pdf"])
def test_prepared_packet_round_trips_exact_approval(medium, request, paths, monkeypatch):
    if medium == "native_pdf":
        case, _, pin = request.getfixturevalue("native_document")
    else:
        case, pin = request.getfixturevalue("document"), None
    args, target, original_plan, approval = case
    original_root, derived_root, bundle_id, target_chunk_id = args
    before = _inventory(case)
    journal = Path(approval.journal_root)
    assert not tuple(journal.iterdir())
    # The fixture has already published its original and derived records.
    monkeypatch.setattr(Store, "__init__", _unexpected)
    monkeypatch.setattr(OriginalStore, "__init__", _unexpected)
    end = time.monotonic() + 25.0
    descriptors = fd_count()
    prepared = _prepare(case, paths, end=end, native_page_sha256=pin)
    assert prepared == _prepare(case, paths, end=end, native_page_sha256=pin)
    assert fd_count() == descriptors
    assert _inventory(case) == before and not tuple(journal.iterdir())
    assert all(not Path(path).exists() for path in paths.values())

    reference = prepared.reference
    assert prepared.plan_bytes == original_plan.plan_bytes
    assert reference.declaration_path == paths["declaration_path"]
    assert reference.job_id == approval.job_id == original_plan.job_id
    assert reference.chunk_id == target_chunk_id == target.chunk_id
    assert reference.bundle_id == bundle_id
    assert reference.plan_sha256 == approval.plan_sha256 == sha256(prepared.plan_bytes).hexdigest()
    assert reference.model == approval.model and reference.output_reserve == approval.output_reserve
    assert reference.journal_root == approval.journal_root
    assert reference.journal_identity == (approval.journal_device, approval.journal_inode)
    assert reference.native_page_sha256 == pin

    directory = Path(reference.declaration_path).parent
    assert _write_private(directory, "plan.json", prepared.plan_bytes) == paths["plan_path"]
    assert _write_private(directory, "declaration.json", prepared.declaration_bytes) == (
        reference.declaration_path
    )
    loaded = load_command_input(reference.declaration_path, reference.job_id, end)
    assert fd_count() == descriptors
    assert loaded.end is end and loaded.plan_bytes == original_plan.plan_bytes
    assert loaded.job_id == reference.job_id and loaded.target_identity == reference.chunk_id
    assert loaded.bundle_id == reference.bundle_id and loaded.journal == reference.journal_root
    assert (loaded.original, loaded.bundle, loaded.output) == (
        original_root, derived_root, paths["output_root"],
    )
    assert (loaded.config, loaded.plan_path) == (paths["config_path"], paths["plan_path"])
    assert (loaded.mode, loaded.adapter_allowance, loaded.transport_allowance) == ("gateway", 0, 1)
    authority = json.loads(Path(approval.authority_path).read_bytes())
    assert loaded.grants.model_dump(mode="json") == authority["grants"]
    assert loaded.restrictions.model_dump(mode="json") == authority["restrictions"]
    assert (loaded.policy, loaded.runtime) == (authority["policy"], authority["runtime"])
    assert loaded.parent_view_fingerprint == json.loads(original_plan.plan_bytes)[
        "parent_view_fingerprint"
    ]


@pytest.mark.parametrize(
    ("field", "changed"),
    [
        ("job_id", "sha256:" + "1" * 64),
        ("plan_sha256", "2" * 64),
        ("authority_sha256", "3" * 64),
        ("output_reserve", 1),
        ("journal_device", 0),
        ("journal_inode", 1),
    ],
)
def test_incompatible_approval_refuses(document, paths, field, changed):  # noqa: F811
    approval = document[-1]
    assert getattr(approval, field) != changed
    _refused(document, paths, approval=replace(approval, **{field: changed}))


def test_changed_model_refuses(document, paths):  # noqa: F811
    approval = document[-1]
    model = approval.model.model_copy(update={"name": "another-synthetic-model"})
    _refused(document, paths, approval=replace(approval, model=model))


def test_checked_scope_must_still_admit_document(document, paths):  # noqa: F811
    approval = document[-1]
    path = Path(approval.authority_path)
    authority = json.loads(path.read_bytes())
    authority["restrictions"]["versions"] = []
    raw = json.dumps(authority).encode()
    path.write_bytes(raw)
    _refused(document, paths, approval=replace(approval, authority_sha256=sha256(raw).hexdigest()))


@pytest.mark.parametrize("binding", ["missing", "changed"])
def test_native_packet_requires_independent_pin(native_document, paths, binding):  # noqa: F811
    case, _, approved = native_document
    pin = None if binding == "missing" else ("0" if approved[0] != "0" else "1") + approved[1:]
    _refused(case, paths, native_page_sha256=pin)


@pytest.mark.parametrize("field", ["declaration_path", "plan_path", "config_path", "output_root"])
def test_inadmissible_operator_path_precedes_document_read(
    document, paths, monkeypatch, field,  # noqa: F811
):
    monkeypatch.setattr(packet, "prepare_serving_document_job", _unexpected)
    _refused(document, paths, **{field: "relative/path"})


@pytest.mark.parametrize("conflict", ["same-file", "inside-store", "output-overlap", "root-alias"])
def test_conflicting_path_roles_refuse_before_document_read(
    document, paths, tmp_path, monkeypatch, conflict,  # noqa: F811
):
    original_root, derived_root, _, _ = document[0]
    alias = tmp_path / "original-alias"
    alias.symlink_to(original_root, target_is_directory=True)
    changes = {
        "same-file": {"config_path": paths["plan_path"]},
        "inside-store": {"declaration_path": str(Path(derived_root) / "declaration.json")},
        "output-overlap": {"output_root": derived_root},
        "root-alias": {"output_root": str(alias / "output")},
    }
    monkeypatch.setattr(packet, "prepare_serving_document_job", _unexpected)
    _refused(document, paths, **changes[conflict])


@pytest.mark.parametrize("change", ["authority", "journal-mode", "journal-replaced", "expired"])
def test_packet_rechecks_protected_inputs_after_readers_close(
    document, paths, monkeypatch, change,  # noqa: F811
):
    approved = document[-1]
    root = Path(approved.journal_root)
    end = time.monotonic() + 20.0
    before = fd_count()
    original_prepare = packet.prepare_serving_document_job

    def prepare(*args, **kwargs):
        assert kwargs["end"] is end
        result = original_prepare(*args, **kwargs)
        assert fd_count() == before
        if change == "authority":
            path = Path(approved.authority_path)
            path.write_bytes(path.read_bytes() + b"\n")
        elif change == "journal-mode":
            root.chmod(0o750)
        elif change == "journal-replaced":
            root.rename(root.with_name("prior-journal"))
            root.mkdir(mode=0o700)
        else:
            monkeypatch.setattr(document_job, "_now", lambda: end)
        return result

    monkeypatch.setattr(packet, "prepare_serving_document_job", prepare)
    _refused(document, paths, end=end)


def test_elapsed_end_refuses_before_document_read(document, paths, monkeypatch):  # noqa: F811
    monkeypatch.setattr(packet, "prepare_serving_document_job", _unexpected)
    _refused(document, paths, end=time.monotonic() - 0.1)


def test_reader_interruption_keeps_identity_and_closes_both_readers(
    document, paths, monkeypatch,  # noqa: F811
):
    interruption = KeyboardInterrupt()
    closed = []
    close_derived = Store.close
    close_original = OriginalStore.close

    def derived_close(store):
        close_derived(store)
        closed.append("derived")
        raise interruption

    def original_close(store):
        close_original(store)
        closed.append("original")

    monkeypatch.setattr(Store, "close", derived_close)
    monkeypatch.setattr(OriginalStore, "close", original_close)
    before = fd_count()
    with pytest.raises(KeyboardInterrupt) as observed:
        _prepare(document, paths)
    assert observed.value is interruption
    assert closed == ["derived", "original"] and fd_count() == before
    assert not Path(paths["declaration_path"]).exists()
    assert not Path(paths["plan_path"]).exists()
