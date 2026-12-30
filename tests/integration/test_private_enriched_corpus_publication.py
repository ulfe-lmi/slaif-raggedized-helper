"""Checked local publication over two stored documents with synthetic encoders."""

from contextlib import closing
from dataclasses import replace
import errno
import hashlib
import json
import os
import subprocess
from types import SimpleNamespace

import pytest

import test_contextualization_owned_reuse as annotation
from test_embedding_artifacts import setup_tree, write_config
from test_enriched_gpu_embedding_producer_composition import _LAUNCH_KEYS, _harness, _worker_args
from test_gpu_worker_launch import _prepared_fixture
from test_native_tokenizers import make_native
from test_private_enriched_batch_production import _accepted, _complete_owner
from test_private_enriched_batch_publication import (
    _observe_synthetic_cpu_query,
    construction_calls,  # noqa: F401
)
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401
from test_retrieval_representation_composition import make_bundle

from slaif_raggedized_helper import (
    derived_store,
    embedding_artifacts,
    embedding_batch_store,
    gpu_embedding_producer,
    ingestion_store,
    private_enriched_batch_production,
    private_enriched_batch_publication as publication,
    raw_snapshot_construction as construction,
    raw_snapshot_directory,
    raw_snapshot_publication,
    raw_snapshot_selection,
    schema,
    vector_codec,
)
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest


@pytest.fixture
def corpus(tmp_path, server, monkeypatch, request):
    paths, native, make = make_native(tmp_path)
    model = tmp_path / "model"
    manifest = setup_tree(model)
    write_config(model, manifest, "tokenizer", paths[0].read_bytes())
    manifest_bytes = json.dumps(manifest).encode()
    inventory = embedding_artifacts.verify_artifacts(manifest_bytes, model)
    weights = next(item for item in inventory.files if item.role == "weights")
    definition = schema.EmbeddingDefinition(
        model_name="BAAI/bge-m3",
        checkpoint_revision=inventory.model_revision,
        checkpoint_sha256=weights.sha256,
        tokenizer_revision=inventory.model_revision,
        pooling="cls",
        dimensions=1024,
    )
    tokenizer = replace(
        make(model / "tokenizer.json", "bge_representation"),
        model_revision=inventory.model_revision,
    )
    definitions = make(paths[0], "bge_body"), tokenizer, make(paths[1], "reranker_pair")
    query_args = _worker_args(
        (None, None, None, (), manifest_bytes, model, definition, tokenizer, None, native)
    )[4:10]
    prepared, reservation = _prepared_fixture(tmp_path, monkeypatch)
    launch = gpu_embedding_producer.LaunchInputs(*(prepared[key] for key in _LAUNCH_KEYS))
    input_root = tmp_path / "input"
    input_root.mkdir()
    derived_root = annotation._store_root(tmp_path, "shared")
    publication_root = annotation._store_root(tmp_path, "candidate")
    observations = []

    def observe():
        observations.append(annotation.POLICY)
        return annotation.POLICY

    authority = dict(
        grants=annotation.GRANTS_OK,
        restrictions=None,
        template_id=annotation.TEMPLATE_ID,
        policy=annotation.POLICY,
        policy_observation=observe,
    )
    with (
        closing(reservation),
        closing(OriginalStore(tmp_path / "originals")) as originals,
        derived_store.Store(derived_root) as derived,
    ):
        documents = {}
        groups = []
        for index, (name, raw) in enumerate(
            (
                ("pump", b"# Pump\n\nhello world. hello world.\n"),
                ("valve", b"# Valve\n\nhello valve. hello pressure relief valve.\n"),
            )
        ):
            relative = name + ".md"
            (input_root / relative).write_bytes(raw)
            (source,) = parse_manifest(
                json.dumps(
                    dict(
                        schema_version=1,
                        sources=[
                            dict(
                                logical_id=name,
                                relative_path=relative,
                                display_uri="urn:owned-" + name,
                                corpus="ctx",
                                access_labels=["internal"],
                                processing_approved=True,
                                redistribution_rights="allowed",
                                media_type="text/markdown",
                                version="1",
                                size=len(raw),
                                sha256=hashlib.sha256(raw).hexdigest(),
                            )
                        ],
                    )
                ).encode()
            ).sources
            revision = originals.admit(input_root, source)
            bundle_definitions = definitions
            if index == 1 and getattr(request, "param", None) == "different-chunk-policy":
                body, representation, reranker = definitions
                bundle_definitions = (
                    replace(body, model_revision="other-synthetic-revision"),
                    representation,
                    reranker,
                )
            metadata, members, _, _ = make_bundle(originals, revision, bundle_definitions, native)
            bundle_id = ingestion_store.publish(originals, derived, metadata, members)
            bundle = ingestion_store.load(originals, derived, bundle_id)
            (target,) = bundle.chunks
            owner_request, peer = _complete_owner(
                bundle,
                target,
                derived,
                annotation._journal_root(tmp_path, f"annotation-{name}"),
                server,
                observe,
                index,
            )
            production_args = dict(
                chunk_ids=(target.chunk_id,),
                requests=(owner_request,),
                **authority,
                runtime=None,
                authorization_provider=lambda plan, boundary: "a" * 64,
                manifest_bytes=query_args[0],
                artifact_root=model,
                embedding_definition=definition,
                tokenizer_definition=tokenizer,
                expected_inventory_id=query_args[4],
                native_runtime=native,
                launch_inputs=launch,
                reservation=reservation,
                journal_root=annotation._journal_root(tmp_path, f"embedding-{name}"),
            )
            harness_root = tmp_path / f"worker-{name}"
            harness_root.mkdir()
            intercept, starts, descriptors = _harness(harness_root)
            with monkeypatch.context() as patch:
                # The existing harness owns one read-only script per launch.
                patch.setattr(subprocess.Popen, "__init__", intercept)
                try:
                    produced, owners = private_enriched_batch_production.produce_enriched_batch(
                        originals, derived, bundle_id, **production_args
                    )
                finally:
                    for fd in descriptors:
                        os.close(fd)
            assert peer.count("/v1/responses") == 1
            assert starts == [1] and not produced.reused
            groups.append((bundle_id, produced, owners))
            documents[bundle_id] = (revision, raw, target, owner_request)
        assert len({produced.batch.container_id for _, produced, _ in groups}) == 2
        query = _observe_synthetic_cpu_query(query_args, tmp_path, monkeypatch)
        yield SimpleNamespace(
            documents=documents,
            root=publication_root,
            observations=observations,
            args=dict(
                originals=originals,
                derived=derived,
                store_root=str(publication_root),
                groups=tuple(sorted(groups, reverse=True)),
                query=query,
                active_bundle_ids=tuple(sorted(documents)),
                withdrawn_revisions=("sha256:" + "1" * 64,),
                **authority,
            ),
        )


def test_publishes_two_verified_originals(corpus, construction_calls, monkeypatch):  # noqa: F811
    def unexpected_dispatch(*args, **kwargs):
        pytest.fail("the publication test reached dispatch or selection")

    monkeypatch.setattr(subprocess, "Popen", unexpected_dispatch)
    monkeypatch.setattr(
        raw_snapshot_selection, "compare_and_select_enriched_data", unexpected_dispatch
    )
    reopened = []
    actual_reader = raw_snapshot_directory.load_enriched_directory

    def observe_reopen(*args, **kwargs):
        data = actual_reader(*args, **kwargs)
        reopened.append(data)
        return data

    monkeypatch.setattr(raw_snapshot_directory, "load_enriched_directory", observe_reopen)
    clock = [10.0]
    actual_load = ingestion_store.load

    def timed_load(*args):
        bundle = actual_load(*args)
        clock[0] += 0.125
        return bundle

    monkeypatch.setattr(publication, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(ingestion_store, "load", timed_load)
    corpus.observations.clear()
    result = publication.publish_enriched_corpus(**corpus.args, deadline_ms=120000)
    assert construction_calls.budgets == [119750]
    assert construction_calls.results == [result] and result is construction_calls.results[0]
    assert (result.row_count, result.source_count, result.partition_count) == (2, 2, 1)
    assert (result.state, result.qualification) == ("PUBLISHED_DATA", "NOT_QUALIFIED")
    assert corpus.observations and set(corpus.observations) == {annotation.POLICY}
    (data,) = reopened
    assert data.snapshot_id == result.snapshot_id
    snapshot = corpus.root / "snapshots" / result.snapshot_id[7:]
    assert list(snapshot.parent.iterdir()) == [snapshot]
    assert (snapshot / ".core.json").read_bytes() == data.core_bytes
    assert not (corpus.root / "current.json").exists()
    assert data.membership.withdrawn_revisions == corpus.args["withdrawn_revisions"]

    query = corpus.args["query"]
    embedding = json.loads(data.core_bytes)["embedding"]
    batches = {bundle_id: produced for bundle_id, produced, _ in corpus.args["groups"]}
    execution_ids = {produced.execution_fingerprint for produced in batches.values()}
    assert embedding["space_id"] == query.space_id
    assert embedding["definition_fingerprint"] == query.definition_fingerprint
    assert embedding["query_policy_fingerprint"] == query.query_policy_id
    assert embedding["query_execution_fingerprint"] == query.execution_fingerprint[7:]
    assert query.execution_fingerprint[7:] not in execution_ids
    assert embedding["corpus_execution_fingerprints"] == sorted(execution_ids)
    assert embedding["precision_qualification_ref"] is None

    entries = {entry.bundle_container_id: entry for entry in data.membership.entries}
    assert entries.keys() == batches.keys()
    assert {row.bundle_container_id for row in data.row_map.rows} == batches.keys()
    references = {ref.ordinal: ref for ref in data.membership.references}
    (partition,) = data.partitions
    dense = vector_codec.decode(
        partition.dense.container_bytes,
        partition.dense.container_sha256,
        embedding_batch_store.POLICY,
    )
    assert dense.shape == (2, 1024)
    for bound in partition.bound_rows:
        row = bound.declaration
        bundle_id = row.bundle_container_id
        produced = batches[bundle_id]
        revision, raw, target, owner = corpus.documents[bundle_id]
        assert corpus.args["originals"].read_original(revision.revision_id) == raw
        assert json.loads(bound.chunk_bytes) == target.model_dump(mode="json")
        entry = entries[bundle_id]
        assert entry.revision_id == row.revision_id == revision.revision_id
        assert entry.ordinals == (row.ordinal,)
        assert row.chunk_id == target.chunk_id
        assert (row.batch_container_id, row.batch_row) == (produced.batch.container_id, 0)
        assert dense.matrix[row.partition_row].tobytes() == produced.batch.matrix[0].tobytes()
        job_id, member = _accepted(owner, corpus.args["derived"])
        ref = references[row.ordinal]
        assert ref.job_id == job_id
        assert ref.plan_sha256 == hashlib.sha256(owner.plan_bytes).hexdigest()
        assert ref.member_sha256 == hashlib.sha256(member).hexdigest()


def test_preparation_refusals_leave_publication_untouched(
    corpus,
    construction_calls,  # noqa: F811
    monkeypatch,
):
    second, first = corpus.args["groups"]

    def refused(**changes):
        with pytest.raises(publication.PreparationRefused) as caught:
            publication.publish_enriched_corpus(**(corpus.args | changes))
        assert str(caught.value) == "enriched corpus publication preparation refused"
        assert caught.value.__suppress_context__
        assert construction_calls.budgets == []
        assert list(corpus.root.iterdir()) == []

    refused(groups=(first, (second[0], first[1], second[2])))
    refused(groups=(first, (second[0], second[1], ())))
    refused(groups=(first, (second[0], second[1], first[2])))
    refused(groups=(first, first))
    refused(groups=(first,))
    refused(active_bundle_ids=(first[0],))
    refused(withdrawn_revisions=(corpus.documents[second[0]][0].revision_id,))
    refused(policy_observation=None)
    refused(groups=())
    refused(groups=(first,) * 129)
    # This oversized inventory reaches the aggregate cap with valid group shapes.
    oversized = tuple((f"{i:064x}", first[1], first[2] * 128) for i in range(33))
    refused(groups=oversized, active_bundle_ids=tuple(group[0] for group in oversized))

    clock = [10.0]
    loads = []
    actual_load = ingestion_store.load

    def elapsed(*args):
        bundle = actual_load(*args)
        loads.append(args[-1])
        clock[0] += 0.125
        return bundle

    with monkeypatch.context() as patch:
        patch.setattr(publication, "time", SimpleNamespace(monotonic=lambda: clock[0]))
        patch.setattr(ingestion_store, "load", elapsed)
        refused(deadline_ms=200)
    assert tuple(loads) == corpus.args["active_bundle_ids"]

    interruption = KeyboardInterrupt()

    def interrupted(*args):
        if args[-1] == second[0]:
            raise interruption
        return actual_load(*args)

    monkeypatch.setattr(ingestion_store, "load", interrupted)
    with pytest.raises(KeyboardInterrupt) as caught:
        publication.publish_enriched_corpus(**corpus.args)
    assert caught.value is interruption
    assert construction_calls.budgets == []
    assert list(corpus.root.iterdir()) == []


@pytest.mark.parametrize("corpus", ["different-chunk-policy"], indirect=True)
def test_inconsistent_second_declaration_refuses_before_construction(
    corpus,
    construction_calls,  # noqa: F811
):
    # Both normal producer results bind their own original chunking policies.
    assert len({doc[2].policy_id for doc in corpus.documents.values()}) == 2
    with pytest.raises(publication.PreparationRefused):
        publication.publish_enriched_corpus(**corpus.args)
    assert construction_calls.budgets == []
    assert list(corpus.root.iterdir()) == []


def test_late_publication_uncertainty_passes_through(
    corpus,
    construction_calls,  # noqa: F811
    monkeypatch,
):
    snapshots = corpus.root / "snapshots"
    snapshots.mkdir(mode=0o700)
    parent = snapshots.stat()
    actual_fsync = os.fsync
    actual_rename = raw_snapshot_publication._rename_noreplace
    renamed = []

    def observed_rename(parent_fd, old, new):
        actual_rename(parent_fd, old, new)
        renamed.append(new)

    def scoped_flush_failure(fd):
        st = os.fstat(fd)
        if renamed and (st.st_dev, st.st_ino) == (parent.st_dev, parent.st_ino):
            raise OSError(errno.EIO, "synthetic snapshot directory flush failure")
        return actual_fsync(fd)

    monkeypatch.setattr(raw_snapshot_publication, "_rename_noreplace", observed_rename)
    monkeypatch.setattr(os, "fsync", scoped_flush_failure)
    with pytest.raises(construction.EnrichedConstructionError) as caught:
        publication.publish_enriched_corpus(**corpus.args)
    assert caught.value is construction_calls.errors[0]
    assert len(construction_calls.budgets) == 1
    assert caught.value.stage == "publication"
    assert caught.value.publication_attempted and caught.value.publication_may_exist
    assert not caught.value.selection_attempted
    (candidate_id,) = renamed
    assert caught.value.candidate_snapshot_id == "sha256:" + candidate_id
    assert (snapshots / candidate_id / ".core.json").is_file()
    assert not (corpus.root / "current.json").exists()
