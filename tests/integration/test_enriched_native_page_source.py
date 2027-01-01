"""Stored enriched row admission for a checked synthetic two-page PDF."""

import json
import subprocess
from contextlib import closing
from dataclasses import asdict, replace

import numpy as np
import pytest

from slaif_raggedized_helper import context_worker as cw
from slaif_raggedized_helper import derived_store, embedding_batch_store, embedding_vectors
from slaif_raggedized_helper import enriched_retrieval as er
from slaif_raggedized_helper import enriched_snapshot_source_rows as esr
from slaif_raggedized_helper import ingestion_store, provenance_records as p
from slaif_raggedized_helper import raw_snapshot_rows, retrieval_representation
from slaif_raggedized_helper import schema, vector_codec
from slaif_raggedized_helper.source_admission import OriginalStore
from test_contextualization_command_builder import _rebuild
from test_contextualization_native_page_inputs import (
    GRANTS,
    TITLE,
    authored_pdf,  # noqa: F401 - dependency of pinned_pdf
    compare_offline,
    no_pdf_work,
    open_input,
    pdf_stores,  # noqa: F401 - dependency of pinned_pdf
    pinned_pdf,  # noqa: F401 - dependency of worker_input
    publish_pdf,
)
from test_contextualization_native_page_worker import worker_input  # noqa: F401
import test_contextualization_owned_reuse as v2
from test_enriched_existing_complete_row_owner import _journal_files
from test_enriched_snapshot_source_rows_composition import (
    DEFINITION_FINGERPRINT,
    SPACE_ID,
    _durable_evidence,
    _rendered,
    digest,
    wire,
)
from test_parent_request_seam_composition import TEMPLATE_ID, make_generator
from test_private_native_page_comparison import native_pdf


def _stored_row(derived, bundle_id, bundle, rep, matrix):
    scope = bundle.scope.model_dump(mode="json")
    partition = schema.fingerprint(dict(
        schema=1, corpus=scope["corpus"], version=scope["version"], labels=scope["labels"],
    ))
    fields = dict(
        chunk_id=rep.chunk_id, revision_id=rep.revision_id, extraction_id=rep.extraction_id,
        representation_id=rep.representation_id, rendered_sha256=rep.rendered_sha256,
        source_scope_sha256=schema.fingerprint(dict(kind="embedding-source-scope-v1",
                                                   scope=scope))[7:],
        input_sha256=rep.count.input_sha256, token_count=rep.count.count,
    )
    deps = dict(
        space_id=SPACE_ID, inventory_id="b" * 64,
        definition_fingerprint=DEFINITION_FINGERPRINT[7:], execution_fingerprint="d" * 64,
        tokenizer_sha256=rep.count.artifact_sha256,
        representation_policy_fingerprint=schema.fingerprint(dict(
            kind=esr.ENRICHED_POLICY_KIND,
            enriched_policy=asdict(retrieval_representation.EnrichedPolicy()),
            batch_policy=asdict(retrieval_representation.BatchPolicy()),
        ))[7:],
        normalization_policy_id=embedding_vectors.POLICY_ID,
    )
    codec = embedding_batch_store.POLICY
    encoded = vector_codec.encode(matrix, codec)
    batch_metadata = wire(dict(
        schema=1, kind="embedding-batch-v1", dependencies=deps, rows=[fields],
        vector_container_sha256=encoded.container_sha256,
        vector_payload_sha256=encoded.payload_sha256,
        codec_policy_fingerprint=codec.fingerprint(),
    ))
    batch_id = embedding_batch_store.publish(derived, batch_metadata, encoded.container)
    row = raw_snapshot_rows.Row(
        ordinal=0, partition_id=partition, partition_row=0, **fields,
        bundle_container_id=bundle_id, bundle_metadata_sha256=digest(bundle.metadata_json),
        batch_container_id=batch_id, batch_metadata_sha256=digest(batch_metadata),
        batch_row=0, execution_fingerprint=deps["execution_fingerprint"],
    )
    return row, batch_metadata


def test_native_pdf_row_matches_checked_bundle_before_owner(
    worker_input, pinned_pdf, pdf_stores, tmp_path, server, monkeypatch,  # noqa: F811
):
    bundle, plan, _, _ = worker_input
    args, published, _ = pinned_pdf
    profile = pdf_stores[3]
    alternate_args, alternate = publish_pdf(pdf_stores, native_pdf(), query="café")
    alternate_pin = compare_offline(alternate_args, profile)
    assert alternate_args[2] != args[2]
    assert alternate.revision == published.revision and alternate.dependency == published.dependency
    assert alternate.blocks == published.blocks and alternate.pages == published.pages

    builder = _rebuild(bundle, plan.plan_bytes)
    target = bundle.target
    context = "AAAA"
    response = v2._annotation_json(context, [bundle.blocks[0].block_id])
    srv = server(v2._completed_scenario([v2._message_item("m_native_page", response)]))
    generator, _ = make_generator(srv.url)
    journal = v2._journal_root(tmp_path, "native-page-journal")
    with closing(OriginalStore(args[0])) as originals, derived_store.Store(args[1]) as derived:
        with v2._dispatch(
            journal, plan.plan_bytes, builder, generator, rev_a=bundle.revision,
            registry=bundle.registry, blocks=bundle.blocks, target=target, grants=GRANTS,
        ) as outcome:
            assert outcome.status == "RUNNING", outcome.validation
            assert outcome.accepted is not None
            with outcome.publish(derived):
                pass
        envelope, accepted_member = _durable_evidence(journal, plan.plan_bytes, derived)
        assert envelope["events"][-1]["state"]["status"] == "COMPLETE"
        assert srv.count("/v1/responses") == 1

        rep = er._owned_enriched_render(
            journal, plan.plan_bytes, builder, original=bundle.revision,
            registry=bundle.registry, approved_blocks=bundle.blocks, target=target, grants=GRANTS,
            restrictions=None, template_id=TEMPLATE_ID, policy=v2.POLICY, store=derived,
            definition=profile.bge_representation, native_runtime=profile.native_runtime,
        )
        matrix = np.zeros((1, 1024), dtype="<f4")
        matrix[0, 7] = 1.0
        row, batch_metadata = _stored_row(derived, args[2], published, rep, matrix)
        assert originals.read_original(target.revision_id) == native_pdf()
        assert [(block.page_ref, block.text) for block in published.blocks] == [
            ("page:1", "AAAA\n"), ("page:2", "BBBBB\n"),
        ]
        before = _journal_files(journal)
        assert before is not None

        def unexpected(*args, **kwargs):
            pytest.fail("the read started a worker or published an artifact")

        no_pdf_work(monkeypatch)
        monkeypatch.setattr(subprocess, "Popen", unexpected)
        monkeypatch.setattr(retrieval_representation, "Session", unexpected)
        monkeypatch.setattr(derived_store.Store, "publish", unexpected)

        def entry(load, expected_row=row, **overrides):
            options = dict(
                journal_root=journal, plan_bytes=plan.plan_bytes, builder=builder, grants=GRANTS,
                restrictions=None, template_id=TEMPLATE_ID, policy=v2.POLICY, space_id=SPACE_ID,
                definition_fingerprint=DEFINITION_FINGERPRINT,
            )
            options.update(overrides)
            return load(originals, derived, expected_row, **options)

        loads = (esr.load_owned_enriched_row, esr.load_verified_enriched_row)
        ordinary, verified = (entry(load) for load in loads)
        assert ordinary == verified
        assert ordinary.owner_evidence is None
        assert verified.owner_evidence == er.VerifiedOwnerEvidence(
            outcome.job_id, digest(plan.plan_bytes), digest(accepted_member),
        )
        bound = verified.bound_row
        assert bound.declaration == row
        assert bound.rendered_text == _rendered(TITLE, target.heading_path, context, target.text)
        assert bound.rendered_text == rep.text
        assert verified.batch_metadata == batch_metadata
        assert verified.vector_bytes == matrix[0].tobytes()
        assert json.loads(bound.chunk_bytes) == target.model_dump(mode="json")
        assert json.loads(bound.source_bytes) == published.revision.source.model_dump(mode="json")
        assert json.loads(bound.scope_bytes) == published.scope.model_dump(mode="json")
        reopened = ingestion_store.load(originals, derived, row.bundle_container_id)
        assert reopened.blocks == published.blocks
        blocks = {block.block_id: block for block in reopened.blocks}
        spans = [
            fragment for fragment in target.fragments if isinstance(fragment, p.SourceFragment)
        ]
        assert spans
        for span in spans:
            block = blocks[span.block_id]
            assert block.text[span.start:span.end] == span.copied_text
            assert block.page_ref in ("page:1", "page:2")

        def refused(load, expected_row=row, **overrides):
            with pytest.raises(esr.EnrichedSourceRowsError, match="^enriched source row refused$"):
                entry(load, expected_row, **overrides)

        # The alternate row actually reopens a different verified bundle.
        alternate_target = alternate.chunks[0]
        alternate_row = replace(
            row, bundle_container_id=alternate_args[2],
            bundle_metadata_sha256=digest(alternate.metadata_json),
            chunk_id=alternate_target.chunk_id,
        )
        with open_input(alternate_args, native_page_sha256=alternate_pin) as alternate_inputs:
            assert alternate_inputs.native_page.bundle_id == alternate_row.bundle_container_id

        # This control keeps the exact selected records and substitutes only the
        # other bundle's checked identity. The builder's predicate alone accepts it.
        binding = builder._native_page
        other_identity = replace(binding, bundle_id=alternate_args[2],
                                 native_page_sha256=alternate_pin)
        with monkeypatch.context() as guards:
            def unexpected_owner(*args, **kwargs):
                pytest.fail("the row binding refusal reached an owner handoff")

            guards.setattr(cw, "_owned_source_handoff", unexpected_owner)
            guards.setattr(cw, "_owned_source_handoff_complete", unexpected_owner)
            for load in loads:
                refused(load, alternate_row)
                refused(load, replace(row, bundle_metadata_sha256="0" * 64))
            guards.setattr(builder, "_native_page", None)
            for load in loads:
                refused(load)
            guards.setattr(builder, "_native_page", other_identity)
            assert builder._matches_native_page(bundle.revision, bundle.blocks, target)
            for load in loads:
                refused(load)

        denied = GRANTS.model_copy(update={"labels": ()})
        assert not p.reader_allows(bundle.scope, denied, None)
        with monkeypatch.context() as guards:
            def unexpected_batch(*args, **kwargs):
                pytest.fail("the current authority refusal reached vector admission")

            guards.setattr(embedding_batch_store, "load", unexpected_batch)
            guards.setattr(builder, "_grants", denied)
            for load in loads:
                refused(load, grants=denied)
            guards.setattr(builder, "_grants", GRANTS)
            for load in loads:
                refused(load, replace(row, representation_id="0" * 64))
                observed = []

                def stale_policy():
                    observed.append(v2.POLICY_OTHER)
                    return v2.POLICY_OTHER

                refused(load, policy_observation=stale_policy)
                assert observed == [v2.POLICY_OTHER]

        assert srv.count("/v1/responses") == 1
        assert _journal_files(journal) == before
        assert _durable_evidence(journal, plan.plan_bytes, derived) == (envelope, accepted_member)
