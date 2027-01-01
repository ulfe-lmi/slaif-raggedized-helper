"""Mixed native PDF and structured text through local publication and selection."""

from contextlib import closing
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import (
    embedding_artifacts,
    gpu_embedding_producer,
    ingestion_prepare,
    ingestion_store,
    private_enriched_batch_production as production,
    private_enriched_batch_publication as publication,
    raw_snapshot_construction as construction,
    raw_snapshot_selection as selection,
)
from slaif_raggedized_helper.context_artifacts import decode_accepted
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.enriched_embedding_batch_plan import OwnerRequest
from slaif_raggedized_helper.private_online_serving_annotation_authority import (
    read_approved_serving_annotation_authority,
)
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
)
from slaif_raggedized_helper.provenance_records import Restrictions
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest
from test_annotation_command_template import V2
from test_contextualization_command_input import _write_private
from test_contextualization_native_page_inputs import (
    GRANTS,
    compare_offline,
    pdf_stores,  # noqa: F401
    publish_pdf,
)
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY, _journal_root
from test_document_annotation_template import _config, _peer
from test_embedding_artifacts import write_config
from test_enriched_gpu_embedding_producer_composition import _LAUNCH_KEYS, _harness
from test_gpu_worker_launch import _prepared_fixture
from test_parent_request_seam_composition import SAMPLING
from test_private_enriched_batch_production import _accepted
from test_private_enriched_batch_publication import _observe_synthetic_cpu_query
from test_private_native_page_comparison import native_pdf
from test_private_online_serving_document_annotation import PROMPT_COUNT, RESPONSES_PATH, _run
from test_private_online_serving_document_job import prepare
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401


def _structured_revision(stores, raw, *, logical_id="valve", version="v1"):
    source, original, derived, profile = stores
    relative = f"{logical_id}.txt"
    (source / relative).write_bytes(raw)
    entry = dict(
        logical_id=logical_id, relative_path=relative, display_uri=f"urn:owned-{logical_id}",
        corpus="text", access_labels=["text-label"], processing_approved=True,
        redistribution_rights="prohibited", media_type="text/plain", size=len(raw),
        sha256=sha256(raw).hexdigest(), title=logical_id.capitalize(), version=version,
    )
    manifest = parse_manifest(json.dumps(dict(schema_version=1, sources=[entry])).encode())
    with closing(OriginalStore(original)) as originals:
        revision = originals.admit(source, manifest.sources[0])
    return ingestion_prepare.prepare(
        original, derived, revision.revision_id, "structured_text", profile, "hello",
    )["bundle_id"]


def _annotate(args, bundle, pin, case, server, scope, authority_path, digest):
    prepared = prepare(args, **scope, template_id=V2, native_page_sha256=pin)
    plan = prepared.plan
    target = prepared.inputs.target
    case.mkdir(mode=0o700)
    journal = _journal_root(case, "annotation")
    identity = journal.stat()
    approval = ServingDocumentAnnotationApproval(
        authority_path=authority_path, authority_sha256=digest,
        job_id=plan.job_id, plan_sha256=sha256(plan.plan_bytes).hexdigest(),
        model=MODEL_ROUTE, sampling=SAMPLING, output_reserve=SAMPLING.max_output_tokens,
        journal_root=str(journal), journal_device=identity.st_dev, journal_inode=identity.st_ino,
    )
    block = bundle.blocks[0]
    peer = _peer(server, block, block.text.strip())
    config = _config(peer, json_mode=True, reasoning_none=True)
    receipt = _run(
        (args, target, plan, approval), config, lambda *_: PROMPT_COUNT,
        native_page_sha256=pin,
    )
    assert receipt.result == receipt.durable_status == "COMPLETE"
    assert receipt.resume_path == "dispatch" and peer.paths == [RESPONSES_PATH]
    assert json.loads(peer.requests[0].body)["reasoning"] == {"effort": "none"}
    assert (receipt.job_id, receipt.plan_sha256) == (plan.job_id, approval.plan_sha256)
    return prepared, approval, receipt


@pytest.fixture
def mixed_corpus(pdf_stores, tmp_path, server, monkeypatch):  # noqa: F811
    yield from _mixed_corpus(pdf_stores, tmp_path, server, monkeypatch)


def _mixed_corpus(pdf_setup, tmp_path, server, monkeypatch, *, replacement=False):
    pdf_bytes = native_pdf()
    text_bytes = "Valve\n\nhello valve.\n".encode()
    pdf_args, pdf = publish_pdf(pdf_setup, pdf_bytes)
    pin = compare_offline(pdf_args, pdf_setup[3])
    text_id = _structured_revision(pdf_setup, text_bytes)
    text_inputs = [(text_id, text_bytes)]
    if replacement:
        updated = b"Valve\n\nhello revised valve.\n"
        other = b"Pump\n\nhello pump.\n"
        text_inputs.extend((
            (_structured_revision(pdf_setup, updated, version="v2"), updated),
            (_structured_revision(pdf_setup, other, logical_id="pump"), other),
        ))
    _, original_root, derived_root, profile = pdf_setup
    grants = GRANTS.model_copy(update=dict(
        corpora=("private", "text"), labels=("label", "text-label"),
    ))
    versions = ("v1", "v2") if replacement else ("v1",)
    grants = grants.model_copy(update=dict(versions=versions))
    restrictions = Restrictions(schema_version=1, versions=versions)
    authority_bytes = json.dumps(dict(
        schema=1, grants=grants.model_dump(mode="json"),
        restrictions=restrictions.model_dump(mode="json"),
        template_id=V2, policy=POLICY, runtime=None,
    )).encode()
    authority_path = _write_private(tmp_path / "authority", "approval.json", authority_bytes)
    digest = sha256(authority_bytes).hexdigest()
    authority = read_approved_serving_annotation_authority(
        authority_path, digest, time.monotonic() + 25.0,
    )
    assert authority is not None
    scope = dict(grants=authority.grants, restrictions=authority.restrictions)

    def current_authority(end):
        def observe():
            return authority.bind(min(end, time.monotonic() + 5.0))()
        return dict(
            **scope, template_id=authority.template_id, policy=authority.policy,
            runtime=authority.runtime, policy_observation=observe,
        )

    setup, reservation = _prepared_fixture(tmp_path, monkeypatch)
    artifact_root = Path(setup["artifact_root"])
    manifest = json.loads(setup["manifest"])
    write_config(
        artifact_root, manifest, "tokenizer", profile.bge_representation.artifact.read_bytes(),
    )
    manifest_bytes = json.dumps(manifest).encode()
    inventory = embedding_artifacts.verify_artifacts(manifest_bytes, artifact_root)
    tokenizer = replace(setup["tokenizer"], sha256=profile.bge_representation.sha256)
    model = (
        manifest_bytes, artifact_root, setup["definition"], tokenizer, inventory.inventory_id,
        profile.native_runtime,
    )
    launch = gpu_embedding_producer.LaunchInputs(*(setup[key] for key in _LAUNCH_KEYS))
    root = tmp_path / "publication"
    root.mkdir(mode=0o700)
    with closing(OriginalStore(original_root)) as originals, Store(derived_root) as derived:
        inputs = [(pdf_args[2], pdf, pdf_bytes, pin)]
        inputs.extend(
            (bundle_id, ingestion_store.load(originals, derived, bundle_id), raw, None)
            for bundle_id, raw in text_inputs
        )
        assert pdf.pages == ((1, "native_text"), (2, "native_text"))
        assert {(item.scope.corpus, item.scope.labels) for _, item, _, _ in inputs} == {
            ("private", ("label",)), ("text", ("text-label",)),
        }
        groups = []
        documents = {}
        with closing(reservation):
            for bundle_id, bundle, raw, native_pin in inputs:
                target = bundle.chunks[0]
                args = (str(original_root), str(derived_root), bundle_id, target.chunk_id)
                source = bundle.revision.source
                case = tmp_path / source.logical_id
                if source.version == "v2":
                    case = case.with_name(f"{case.name}-v2")
                prepared, approval, receipt = _annotate(
                    args, bundle, native_pin, case, server, scope, authority_path, digest,
                )
                binding = prepared.builder._native_page
                assert (binding.native_page_sha256 if binding else None) == native_pin
                end = time.monotonic() + 75.0

                current = current_authority(end)
                inputs = prepared.inputs
                request = OwnerRequest(
                    journal_root=Path(approval.journal_root), plan_bytes=prepared.plan.plan_bytes,
                    builder=prepared.builder, original=inputs.revision, registry=inputs.registry,
                    approved_blocks=inputs.blocks, target=inputs.target, store=derived, **current,
                )
                job_id, member = _accepted(request, derived)
                assert (job_id, sha256(member).hexdigest()) == (
                    receipt.job_id, receipt.member_sha256,
                )
                accepted = decode_accepted(member)
                assert accepted.support_block_ids == (bundle.blocks[0].block_id,)
                assert accepted.target_chunk_id == target.chunk_id

                def authorize(plan_bytes, boundary):
                    assert time.monotonic() < end
                    return "a" * 64

                intercept, starts, descriptors = _harness(case)
                with monkeypatch.context() as patch:
                    patch.setattr(subprocess.Popen, "__init__", intercept)
                    try:
                        produced, owners = production.produce_enriched_batch(
                            originals, derived, bundle_id, chunk_ids=(target.chunk_id,),
                            requests=(request,), **current, authorization_provider=authorize,
                            manifest_bytes=model[0], artifact_root=model[1],
                            embedding_definition=model[2], tokenizer_definition=model[3],
                            expected_inventory_id=model[4], native_runtime=model[5],
                            launch_inputs=launch, reservation=reservation,
                            journal_root=_journal_root(case, "embedding"),
                        )
                    finally:
                        for fd in descriptors:
                            os.close(fd)
                assert starts == [1] and not produced.reused
                (owner,) = owners
                assert (owner.chunk_id, owner.plan_bytes, owner.builder) == (
                    target.chunk_id, request.plan_bytes, request.builder,
                )
                groups.append((bundle_id, produced, owners))
                documents[bundle_id] = SimpleNamespace(
                    args=args, bundle=bundle, raw=raw, target=target, pin=native_pin,
                    approval=approval, receipt=receipt,
                )
            reservation.assert_owned()
        assert len({doc.target.policy_id for doc in documents.values()}) == 1
        query = _observe_synthetic_cpu_query(model, tmp_path, monkeypatch)

        yield SimpleNamespace(
            stores=(originals, derived, str(root)), root=root, documents=documents, query=query,
            groups=tuple(sorted(groups, reverse=True)), roster=tuple(sorted(documents)),
            current_authority=current_authority, model=model,
        )


def test_mixed_corpus_publication_and_explicit_selection(mixed_corpus, monkeypatch):
    corpus = mixed_corpus
    assert tuple(group[0] for group in corpus.groups) == corpus.roster[::-1]
    options = dict(query=corpus.query, active_bundle_ids=corpus.roster, withdrawn_revisions=())
    with monkeypatch.context() as guards:
        def unexpected(*args, **kwargs):
            pytest.fail("the incomplete roster reached candidate construction")

        guards.setattr(construction, "build_publish_enriched_data", unexpected)
        with pytest.raises(
            publication.PreparationRefused,
            match="^enriched corpus publication preparation refused$",
        ) as caught:
            publication.publish_enriched_corpus(
                *corpus.stores, corpus.groups[:1], **options,
                **corpus.current_authority(time.monotonic() + 120.0),
            )
        assert caught.value.__suppress_context__
    assert list(corpus.root.iterdir()) == []

    result = publication.publish_enriched_corpus(
        *corpus.stores, corpus.groups, **options,
        **corpus.current_authority(time.monotonic() + 120.0),
    )
    assert (result.state, result.qualification) == ("PUBLISHED_DATA", "NOT_QUALIFIED")
    assert (result.row_count, result.source_count, result.partition_count) == (2, 2, 2)
    snapshots = corpus.root / "snapshots"
    assert list(snapshots.iterdir()) == [snapshots / result.snapshot_id[7:]]
    owners = tuple(owner for _, _, group in corpus.groups for owner in group)
    assert not (corpus.root / "current.json").exists()
    assert selection.read_selected_enriched_data(
        *corpus.stores, owners=owners, **corpus.current_authority(time.monotonic() + 30.0),
    ) is None
    selected = selection.compare_and_select_enriched_data(
        *corpus.stores, result.snapshot_id, None, owners=owners,
        **corpus.current_authority(time.monotonic() + 30.0),
    )
    reopened = selection.read_selected_enriched_data(
        *corpus.stores, owners=owners, **corpus.current_authority(time.monotonic() + 30.0),
    )
    assert reopened == selected
    assert reopened.pointer.generation == 1
    data = reopened.data
    assert reopened.pointer.snapshot_id == data.snapshot_id == result.snapshot_id
    assert (corpus.root / "current.json").read_bytes() == reopened.pointer.pointer_bytes

    entries = {entry.bundle_container_id: entry for entry in data.membership.entries}
    batches = {bundle_id: produced for bundle_id, produced, _ in corpus.groups}
    references = {ref.ordinal: ref for ref in data.membership.references}
    rows = {row.bundle_container_id: row for row in data.row_map.rows}
    assert len(entries) == len(references) == len(rows) == 2
    assert entries.keys() == rows.keys() == corpus.documents.keys()
    for partition in data.partitions:
        (bound,) = partition.bound_rows
        row = bound.declaration
        bundle_id = row.bundle_container_id
        doc = corpus.documents[bundle_id]
        receipt = doc.receipt
        revision_id = doc.bundle.revision.revision_id
        assert corpus.stores[0].read_original(revision_id) == doc.raw
        assert json.loads(bound.chunk_bytes) == doc.target.model_dump(mode="json")
        assert entries[bundle_id].ordinals == (row.ordinal,)
        assert entries[bundle_id].revision_id == row.revision_id == revision_id
        assert row == rows[bundle_id] and row.chunk_id == doc.target.chunk_id
        assert (row.batch_container_id, row.batch_row) == (batches[bundle_id].batch.container_id, 0)
        ref = references[row.ordinal]
        assert (ref.job_id, ref.plan_sha256, ref.member_sha256) == (
            receipt.job_id, receipt.plan_sha256, receipt.member_sha256,
        )
