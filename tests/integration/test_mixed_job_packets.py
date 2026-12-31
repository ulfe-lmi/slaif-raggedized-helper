"""Approved V2 command packets through checked mixed-job inventory preparation."""

from contextlib import closing
from dataclasses import replace
from hashlib import sha256
import time
from unittest.mock import patch

import pytest

from slaif_raggedized_helper import ingestion_prepare, ingestion_store
from slaif_raggedized_helper import private_online_serving_document_packet as packets
from slaif_raggedized_helper import private_online_serving_job_batch_file as batch_file
from slaif_raggedized_helper import private_online_serving_job_inputs as job_inputs
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
)
from slaif_raggedized_helper.provenance_records import Grants, Restrictions
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest
from test_annotation_command_template import V2, v2_plan
from test_contextualization_command_input import _write_private
from test_contextualization_native_page_inputs import (
    authored_pdf,  # noqa: F401 - fixture dependency
    no_pdf_work,
    open_input,
    pdf_stores,  # noqa: F401 - fixture dependency
    pinned_pdf,  # noqa: F401 - fixture dependency
)
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY, _journal_root
from test_parent_request_seam_composition import SAMPLING
from test_private_online_serving_job_batch_file import (
    _leaf,
    _v1_row,
    _wire,
)
from test_private_online_serving_job_inputs import _supply
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401


def _approved_packet(tmp_path, name, args, pin, scope, authority_path, authority_digest, end):
    native = {} if pin is None else {"native_page_sha256": pin}
    with open_input(
        args, grants=scope["grants"], restrictions=scope["restrictions"], end=end, **native,
    ) as inputs:
        plan = v2_plan(inputs, MODEL_ROUTE, POLICY)
    journal = _journal_root(tmp_path, f"{name}-journal")
    identity = journal.stat()
    approval = ServingDocumentAnnotationApproval(
        authority_path=authority_path,
        authority_sha256=authority_digest,
        job_id=plan.job_id,
        plan_sha256=sha256(plan.plan_bytes).hexdigest(),
        model=MODEL_ROUTE,
        sampling=SAMPLING,
        output_reserve=SAMPLING.max_output_tokens,
        journal_root=str(journal),
        journal_device=identity.st_dev,
        journal_inode=identity.st_ino,
    )
    directory = tmp_path / name
    packet = packets.prepare_serving_document_packet(
        *args, approval=approval, native_page_sha256=pin, end=end,
        declaration_path=str(directory / "declaration.json"),
        plan_path=str(directory / "plan.json"),
        config_path=str(tmp_path / "operator" / "config.json"),
        output_root=str(tmp_path / "output"),
    )
    reference = packet.reference
    assert (reference.bundle_id, reference.chunk_id) == args[2:]
    assert (reference.job_id, reference.plan_sha256) == (plan.job_id, approval.plan_sha256)
    assert packet.plan_bytes == plan.plan_bytes
    assert reference.native_page_sha256 == pin
    _write_private(directory, "plan.json", packet.plan_bytes)
    assert _write_private(directory, "declaration.json", packet.declaration_bytes) == (
        reference.declaration_path
    )
    return packet


PLAIN_LITERAL = "Pred ponovnim zagonom preveri števec črpalke."


@pytest.fixture(scope="module")
def published_plain_text(pdf_stores):  # noqa: F811
    source, original, derived, profile = pdf_stores
    raw = f"# Servisno obvestilo\n\n{PLAIN_LITERAL}\n".encode("utf-8")
    (source / "notice.txt").write_bytes(raw)
    entry = dict(
        logical_id="notice", relative_path="notice.txt", display_uri="urn:owned-notice",
        corpus="text", access_labels=["label"], processing_approved=True,
        redistribution_rights="prohibited", media_type="text/plain",
        size=len(raw), sha256=sha256(raw).hexdigest(), title="Servisno obvestilo", version="v1",
    )
    manifest = parse_manifest(_wire(dict(schema_version=1, sources=[entry])))
    with closing(OriginalStore(original)) as originals:
        revision = originals.admit(source, manifest.sources[0])
    bundle_id = ingestion_prepare.prepare(
        original, derived, revision.revision_id, "structured_text", profile, "hello",
    )["bundle_id"]
    with closing(OriginalStore(original)) as originals, Store(derived) as retained:
        return bundle_id, ingestion_store.load(originals, retained, bundle_id)


@pytest.fixture
def mixed_packets(tmp_path, pinned_pdf, published_plain_text, monkeypatch):  # noqa: F811
    pdf_args, pdf, pin = pinned_pdf
    original, derived = pdf_args[:2]
    text_id, text = published_plain_text
    text_target = next(chunk for chunk in text.chunks if PLAIN_LITERAL in chunk.text)
    assert text.revision.revision_id != pdf.revision.revision_id
    assert text_id != pdf_args[2] and text_target.chunk_id != pdf_args[3]
    text_args = (original, derived, text_id, text_target.chunk_id)
    grants = Grants(schema_version=1, corpora=("text", "private"), versions=("v1",),
                    labels=("label",))
    restrictions = Restrictions(schema_version=1, corpora=("text", "private"))
    scope = dict(grants=grants, restrictions=restrictions, template_id=V2,
                 policy=POLICY, runtime=None)
    raw = _wire(scope | {"schema": 1, "grants": grants.model_dump(mode="json"),
                         "restrictions": restrictions.model_dump(mode="json")})
    path = _write_private(tmp_path / "authority", "approval.json", raw)
    no_pdf_work(monkeypatch)
    end = time.monotonic() + 25.0
    pair = tuple(
        _approved_packet(tmp_path, name, args, native_pin, scope, path,
                         sha256(raw).hexdigest(), end)
        for name, args, native_pin in (("text", text_args, None), ("pdf", pdf_args, pin))
    )
    return pair, scope, dict(store_root=original, derived_root=derived)


@pytest.mark.parametrize("order", ["text-first", "pdf-first", "row-mismatch"])
def test_mixed_job_packets(tmp_path, mixed_packets, declaration, app_data, order):  # noqa: F811
    pair, scope, roots = mixed_packets
    if order == "pdf-first":
        pair = pair[::-1]
    expected = tuple(packet.reference for packet in pair)
    if order == "row-mismatch":
        text, pdf = expected
        expected = (text, replace(pdf, native_page_sha256="0" * 64))
        assert expected[1] != pdf
    rows = [_v1_row(ref) | {"native_page_sha256": ref.native_page_sha256} for ref in expected]
    raw = _wire({"schema": 2, "jobs": rows})
    path = _leaf(tmp_path, raw)
    prepared = _supply(tmp_path, declaration, app_data, roots).prepared
    end = prepared.startup_end
    references = batch_file.read_approved_serving_job_batch(path, sha256(raw).hexdigest(), end)
    assert references == expected

    with patch.object(
        job_inputs.inventory, "prepare_serving_owner_inventory",
        wraps=job_inputs.inventory.prepare_serving_owner_inventory,
    ) as handoff:
        if order == "row-mismatch":
            with pytest.raises(job_inputs.ServingJobInputsRefused) as refused:
                job_inputs.prepare_serving_job_inventory(prepared, references, **scope)
            assert refused.value.args == ("private serving job inputs refused",)
            assert refused.value.__cause__ is refused.value.__context__ is None
            handoff.assert_not_called()
            return
        inventory = job_inputs.prepare_serving_job_inventory(prepared, references, **scope)
        handoff.assert_called_once()
        assert handoff.call_args.kwargs["end"] is end

    assert inventory.end is end
    assert (inventory.snapshot_id, inventory.generation) == (
        prepared.declaration.expected_snapshot_id, prepared.declaration.expected_generation,
    )
    approved_rows = handoff.call_args.args[2]
    for owner, row, packet in zip(inventory.owners, approved_rows, pair, strict=True):
        ref = packet.reference
        assert (row.chunk_id, row.job_id, row.plan_sha256) == (
            ref.chunk_id, ref.job_id, ref.plan_sha256,
        )
        assert row.bundle.target.chunk_id == owner.chunk_id == ref.chunk_id
        assert str(owner.journal_root) == ref.journal_root
        assert owner.plan_bytes == row.plan_bytes == packet.plan_bytes
        assert sha256(owner.plan_bytes).hexdigest() == ref.plan_sha256
        binding = owner.builder._native_page
        assert binding is row.bundle.native_page
        if ref.native_page_sha256 is None:
            assert binding is None
            assert row.bundle.revision.source.media_type == "text/plain"
            assert PLAIN_LITERAL in row.bundle.target.text
        else:
            assert (binding.bundle_id, binding.native_page_sha256) == (
                ref.bundle_id, ref.native_page_sha256,
            )
