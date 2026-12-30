"""One checked synthetic PDF through selected enriched data and page excerpts.

The fixture uses isolated PDF extraction and an independent offline approval
of the stored native pages. One synthetic loopback annotation completes its
durable journal. A verified stored basis vector binds to the admitted identity
of the model-free query test session. The fixture yields the actual published,
selected and reopened snapshot, its owner declarations and the original stores
for a later private serving test.

The test checks the authored page text and character spans through the retained
catalog and the original-read gate. A stale policy observation after the read
withholds the excerpt before release. Reopening performs no extraction,
annotation or new artifact publication. The proof covers synthetic pre-HTTP
composition. HTTP, live models, GPU, quality and representative performance
remain unproven. Baseline NOT_RUN. DHA NONE.
"""

import json
import subprocess
import time
from contextlib import closing
from dataclasses import asdict

import numpy as np
import pytest

from slaif_raggedized_helper import (
    context_job_plan,
    derived_store,
    embedding_batch_store,
    embedding_vectors,
    enriched_retrieval,
    enriched_snapshot_partitions,
    enriched_snapshot_source_rows,
    pdf_extraction,
    provenance_records,
    raw_snapshot_catalog,
    raw_snapshot_file_builder,
    raw_snapshot_membership,
    raw_snapshot_pin,
    raw_snapshot_publication,
    raw_snapshot_rows,
    raw_snapshot_selection,
    retrieval_representation,
    schema,
    source_evidence,
    vector_codec,
)
from slaif_raggedized_helper.source_admission import OriginalStore

import test_contextualization_owned_reuse as annotation
from test_contextualization_command_builder import _rebuild
from test_contextualization_native_page_inputs import (
    GRANTS,
    TITLE,
    compare_offline,
    no_pdf_work,
    open_input,
    pdf_stores,  # noqa: F401 - shared native backend fixture
    publish_pdf,
)
from test_enriched_existing_complete_row_owner import _journal_files
from test_enriched_snapshot_file_builder_composition import econtext
from test_enriched_snapshot_query_composition import _session
from test_enriched_snapshot_selection_composition import final_id_of
from test_enriched_snapshot_source_rows_composition import _durable_evidence
from test_owned_enriched_dual_partition_composition import canonical_map, digest, wire
from test_parent_request_seam_composition import TEMPLATE_ID, make_builder, make_generator
from test_private_native_page_comparison import native_pdf

AUTHORED_PAGES = (("page:1", "AAAA\n"), ("page:2", "BBBBB\n"))


def _remaining_ms(end):
    remaining = int((end - time.monotonic()) * 1000)
    assert remaining > 0
    return remaining


def _reopening_guards(guards):
    no_pdf_work(guards)

    def unexpected(*args, **kwargs):
        pytest.fail("the snapshot reopen started a worker or published an artifact")

    guards.setattr(subprocess, "Popen", unexpected)
    guards.setattr(derived_store.Store, "publish", unexpected)
    guards.setattr(raw_snapshot_publication, "publish_enriched_directory", unexpected)


def _store_vector(derived, bundle_id, bundle, representation, identity):
    scope = bundle.scope.model_dump(mode="json")
    partition_id = schema.fingerprint(dict(
        schema=1, corpus=scope["corpus"], version=scope["version"], labels=scope["labels"],
    ))
    header = dict(
        space_id=identity["space"],
        definition_fingerprint=identity["definition"],
        representation_policy_fingerprint=schema.fingerprint(dict(
            kind=enriched_snapshot_source_rows.ENRICHED_POLICY_KIND,
            enriched_policy=asdict(retrieval_representation.EnrichedPolicy()),
            batch_policy=asdict(retrieval_representation.BatchPolicy()),
        ))[7:],
        chunk_policy_fingerprint=bundle.chunks[0].policy_id.removeprefix("sha256:"),
        normalization_policy_id=embedding_vectors.POLICY_ID,
    )
    fields = dict(
        chunk_id=representation.chunk_id,
        revision_id=representation.revision_id,
        extraction_id=representation.extraction_id,
        representation_id=representation.representation_id,
        rendered_sha256=representation.rendered_sha256,
        source_scope_sha256=schema.fingerprint(
            dict(kind="embedding-source-scope-v1", scope=scope)
        )[7:],
        input_sha256=representation.count.input_sha256,
        token_count=representation.count.count,
    )
    corpus_execution = "d" * 64
    dependencies = dict(
        space_id=header["space_id"],
        definition_fingerprint=header["definition_fingerprint"][7:],
        inventory_id=identity["inv"].inventory_id,
        execution_fingerprint=corpus_execution,
        tokenizer_sha256=representation.count.artifact_sha256,
        representation_policy_fingerprint=header["representation_policy_fingerprint"],
        normalization_policy_id=header["normalization_policy_id"],
    )
    matrix = np.zeros((1, 1024), dtype="<f4")
    matrix[0, 7] = 1.0
    codec_policy = embedding_batch_store.POLICY
    encoded = vector_codec.encode(matrix, codec_policy)
    metadata = wire(dict(
        schema=1, kind="embedding-batch-v1", dependencies=dependencies, rows=[fields],
        vector_container_sha256=encoded.container_sha256,
        vector_payload_sha256=encoded.payload_sha256,
        codec_policy_fingerprint=codec_policy.fingerprint(),
    ))
    batch_id = embedding_batch_store.publish(derived, metadata, encoded.container)
    stored = embedding_batch_store.load(derived, batch_id, metadata)
    expected_vector = matrix[0].tobytes()
    assert stored.container_id == batch_id
    assert stored.matrix[0].tobytes() == expected_vector
    row = raw_snapshot_rows.Row(
        ordinal=0, partition_id=partition_id, partition_row=0, **fields,
        bundle_container_id=bundle_id, bundle_metadata_sha256=digest(bundle.metadata_json),
        batch_container_id=batch_id, batch_metadata_sha256=digest(metadata),
        batch_row=0, execution_fingerprint=corpus_execution,
    )
    return row, canonical_map(header, [row]), expected_vector


@pytest.fixture
def native_page_snapshot(pdf_stores, tmp_path, server, monkeypatch):  # noqa: F811
    """Give the next test an active PDF pin, actual selected data and trusted inputs."""
    raw = native_pdf()
    profile = pdf_stores[3]
    extraction_runs = []
    run = pdf_extraction._run

    def track_extraction(*args, **kwargs):
        extraction_runs.append(1)
        return run(*args, **kwargs)

    with monkeypatch.context() as trace:
        trace.setattr(pdf_extraction, "_run", track_extraction)
        args, published_bundle = publish_pdf(pdf_stores, raw)
        assert extraction_runs == [1]
        native_pin = compare_offline(args, profile)
        assert extraction_runs == [1, 1]

    definitions = (profile.bge_body, profile.bge_representation, profile.reranker_pair)
    with monkeypatch.context() as query_setup:
        encoder, identity = _session(
            dict(defs=definitions, runtime=profile.native_runtime), tmp_path, query_setup,
        )
        encoder.close()

    end = time.monotonic() + 30.0
    with open_input(args, native_page_sha256=native_pin, grants=GRANTS, end=end) as bundle:
        assert bundle.native_page.native_page_sha256 == native_pin
        assert bundle.native_page.bundle_id == args[2]
        assert bundle.target == published_bundle.chunks[0]
        assert bundle.scope == published_bundle.scope
        assert bundle.grants == GRANTS
        plain = make_builder(bundle.registry, grants=GRANTS, model=annotation.MODEL_ROUTE)
        planned = plain.build_request(
            bundle.revision.revision_id, bundle.dependency.extraction_id,
            bundle.blocks, bundle.target,
        )
        plan = context_job_plan.build_job_plan(
            planned, bundle.target, template_id=TEMPLATE_ID, policy=annotation.POLICY,
        )

    builder = _rebuild(bundle, plan.plan_bytes, end=end)
    target = bundle.target
    response = annotation._annotation_json("AAAA", [bundle.blocks[0].block_id])
    endpoint = server(annotation._completed_scenario([
        annotation._message_item("m_native_snapshot", response),
    ]))
    generator, _ = make_generator(endpoint.url)
    journal = annotation._journal_root(tmp_path, "snapshot-annotation")
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)

    with (
        closing(OriginalStore(args[0])) as originals,
        derived_store.Store(args[1]) as derived,
        raw_snapshot_pin.PinOwner() as owner,
    ):
        with annotation._dispatch(
            journal, plan.plan_bytes, builder, generator, rev_a=bundle.revision,
            registry=bundle.registry, blocks=bundle.blocks, target=target, grants=GRANTS,
        ) as outcome:
            assert outcome.status == "RUNNING", outcome.validation
            assert outcome.accepted is not None
            with outcome.publish(derived):
                pass
            job_id = outcome.job_id
        durable = _durable_evidence(journal, plan.plan_bytes, derived)
        assert durable[0]["events"][-1]["state"]["status"] == "COMPLETE"
        journal_files = _journal_files(journal)
        assert journal_files
        assert endpoint.count("/v1/responses") == 1

        representation = enriched_retrieval._owned_enriched_render(
            journal, plan.plan_bytes, builder, original=bundle.revision,
            registry=bundle.registry, approved_blocks=bundle.blocks, target=target, grants=GRANTS,
            restrictions=None, template_id=TEMPLATE_ID, policy=annotation.POLICY,
            store=derived, definition=profile.bge_representation,
            native_runtime=profile.native_runtime,
        )
        row, map_bytes, expected_vector = _store_vector(
            derived, args[2], published_bundle, representation, identity,
        )
        context = econtext(
            space_id=identity["space"],
            definition_fingerprint=identity["definition"],
            query_policy_fingerprint=identity["policy"],
            query_execution_fingerprint=identity["execution"],
        )
        declarations = dict(
            owners=(enriched_snapshot_partitions.OwnerDeclaration(
                target.chunk_id, journal, plan.plan_bytes, builder,
            ),),
            grants=GRANTS, restrictions=None, template_id=TEMPLATE_ID, policy=annotation.POLICY,
        )
        observation = [annotation.POLICY]
        observed_policies = []

        def observe_policy():
            observed_policies.append(observation[0])
            return observation[0]

        current = dict(declarations, policy_observation=observe_policy)
        staged = raw_snapshot_file_builder.build_enriched(
            originals, derived, map_bytes, (args[2],), (), context,
            deadline_ms=_remaining_ms(end), **current,
        )
        snapshot_id = final_id_of(staged.core_bytes)
        published = raw_snapshot_publication.publish_enriched_directory(
            originals, derived, str(root), staged.core_bytes, staged.files, **current,
        )
        assert published.created and published.snapshot_id == snapshot_id
        selected = raw_snapshot_selection.compare_and_select_enriched_data(
            originals, derived, str(root), snapshot_id, None,
            deadline_ms=_remaining_ms(end), **current,
        )
        assert (selected.pointer.snapshot_id, selected.pointer.generation) == (snapshot_id, 1)

        with monkeypatch.context() as guards:
            _reopening_guards(guards)
            held = owner._acquire_expected_enriched_selected_data(
                originals, derived, str(root), snapshot_id, 1, end=end, **current,
            )
            assert owner.op.end == end
            assert held.pointer == selected.pointer
            assert held.data == selected.data
            catalog = raw_snapshot_catalog.load_retained_enriched_catalog(
                owner, originals, derived, str(root), deadline_ms=_remaining_ms(end),
            )

        assert catalog.snapshot_id == snapshot_id
        assert digest(catalog.core_bytes) == held.pointer.core_sha256
        assert catalog.row_map_bytes == map_bytes
        assert tuple(json.loads(raw) for raw in catalog.revisions) == (
            bundle.revision.model_dump(mode="json"),
        )
        assert tuple(json.loads(raw) for raw in catalog.dependencies) == (
            bundle.dependency.model_dump(mode="json"),
        )
        assert tuple(json.loads(item.declaration_bytes) for item in catalog.rows) == (asdict(row),)
        assert tuple(item.vector_bytes for item in catalog.rows) == (expected_vector,)
        assert catalog.rows[0].rendered_bytes == representation.text.encode()
        membership = raw_snapshot_membership._parse_enriched(catalog.membership_bytes)
        assert membership.references == (raw_snapshot_membership.OwnerReference(
            0, job_id, digest(plan.plan_bytes), digest(durable[1]),
        ),)
        assert tuple(entry.bundle_container_id for entry in membership.entries) == (args[2],)
        assert originals.read_original(bundle.revision.revision_id) == raw

        yield dict(
            originals=originals, derived=derived, root=str(root), owner=owner, end=end,
            held=held, catalog=catalog, bundle=bundle, bundle_id=args[2], native_pin=native_pin,
            query_identity=identity, declarations=current, observation=observation,
            observed_policies=observed_policies,
        )

        assert endpoint.count("/v1/responses") == 1
        assert _journal_files(journal) == journal_files
        assert _durable_evidence(journal, plan.plan_bytes, derived) == durable
    assert owner.state == "CLOSED"


def test_selected_native_pdf_releases_original_page_anchors(native_page_snapshot, monkeypatch):
    snapshot = native_page_snapshot
    catalog = snapshot["catalog"]
    bundle = snapshot["bundle"]
    row, = catalog.rows
    retained_chunk = provenance_records.admit_record("Chunk", row.chunk_bytes)
    assert retained_chunk == bundle.target
    blocks = [provenance_records.admit_record("Block", raw) for raw in catalog.blocks]
    ordered_blocks = sorted(blocks, key=lambda block: block.order)
    assert [(block.page_ref, block.anchor, block.text) for block in ordered_blocks] == [
        (page, page, text) for page, text in AUTHORED_PAGES
    ]
    blocks_by_id = {block.block_id: block for block in blocks}
    fragments = tuple(
        fragment for fragment in retained_chunk.fragments
        if isinstance(fragment, provenance_records.SourceFragment)
    )
    assert tuple(
        (blocks_by_id[fragment.block_id].page_ref, fragment.start, fragment.end,
         fragment.copied_text) for fragment in fragments
    ) == (("page:1", 0, 5, "AAAA\n"), ("page:2", 0, 6, "BBBBB\n"))

    authority = source_evidence.ExcerptAuthority(
        GRANTS, None, bundle.scope.document_id, bundle.revision.revision_id,
        digest(row.scope_bytes),
    )
    boundaries = []
    verified_reads = []
    verify_read = source_evidence.verify_original_read

    def observe(boundary, admission):
        assert admission.snapshot_id == catalog.snapshot_id
        assert admission.core_sha256 == snapshot["held"].pointer.core_sha256
        boundaries.append(boundary)
        return authority

    def track_read(originals, revision, *, end):
        assert originals is snapshot["originals"]
        assert revision == bundle.revision
        assert end == snapshot["end"]
        data = verify_read(originals, revision, end=end)
        assert data == native_pdf()
        verified_reads.append(revision.revision_id)
        return data

    def expose(hit):
        return source_evidence.expose_retained_original_excerpt(
            snapshot["originals"], snapshot["derived"], snapshot["root"], snapshot["owner"],
            hit, observe, end=snapshot["end"],
        )

    with monkeypatch.context() as guards:
        _reopening_guards(guards)
        guards.setattr(source_evidence, "verify_original_read", track_read)
        hits = []
        for fragment, (page, text) in zip(fragments, AUTHORED_PAGES, strict=True):
            hit = source_evidence.OriginalHit(
                0, bundle.revision.revision_id, digest(row.scope_bytes), retained_chunk.chunk_id,
                row.representation_id, fragment.block_id, fragment.start, fragment.end,
            )
            hits.append(hit)
            excerpt = expose(hit)
            assert (excerpt.anchor, excerpt.start, excerpt.end, excerpt.excerpt_bytes) == (
                page, 0, len(text), text.encode(),
            )
            assert (excerpt.snapshot_id, excerpt.catalog_id) == (
                catalog.snapshot_id, catalog.catalog_id,
            )
            assert (excerpt.revision_id, excerpt.extraction_id, excerpt.scope) == (
                bundle.revision.revision_id, bundle.dependency.extraction_id, bundle.scope,
            )
            assert (excerpt.chunk_id, excerpt.representation_id, excerpt.scope_sha256) == (
                hit.chunk_id, hit.representation_id, hit.scope_sha256,
            )
            assert (excerpt.block_id, excerpt.title, excerpt.version) == (hit.block_id, TITLE, "v1")
        assert verified_reads == [bundle.revision.revision_id] * 2
        assert boundaries == ["before_read", "before_read", "before_return"] * 2

        def stale_after_read(originals, revision, *, end):
            data = track_read(originals, revision, end=end)
            snapshot["observation"][0] = annotation.POLICY_OTHER
            return data

        guards.setattr(source_evidence, "verify_original_read", stale_after_read)
        boundaries.clear()
        with pytest.raises(source_evidence.SourceEvidenceError, match="^original excerpt refused$"):
            expose(hits[1])
        assert verified_reads == [bundle.revision.revision_id] * 3
        assert boundaries == ["before_read", "before_read"]
        assert snapshot["observed_policies"][-1] == annotation.POLICY_OTHER

        snapshot["observation"][0] = annotation.POLICY
        owner = snapshot["owner"]
        assert owner.check(deadline_ms=_remaining_ms(snapshot["end"])) is snapshot["held"]
