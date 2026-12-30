"""Model-free one-batch publication over owned originals and durable producer output."""

from dataclasses import replace
import errno
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
from types import SimpleNamespace

import pytest

from test_enriched_producer_publication_composition import (
    _produce_default,
    journey,  # noqa: F401
    producer,
    v2,
    world,  # noqa: F401
)
from test_cpu_embedding_worker_composition import FAKE
from test_enriched_replacement_owner_handoff_composition import RUNTIME
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401

from slaif_raggedized_helper import (
    cpu_embedding_worker,
    derived_store,
    embedding_batch_plan,
    embedding_batch_store,
    enriched_snapshot_partitions,
    ingestion_store,
    native_tokenizers,
    private_enriched_batch_publication as batch_publication,
    query_embedding,
    raw_snapshot_construction as construction,
    raw_snapshot_directory,
    raw_snapshot_publication,
    schema,
    vector_codec,
)


def _observe_synthetic_cpu_query(args, tmp_path, monkeypatch):
    """The real resident protocol observes the same inventory under a test-only CPU framework."""
    script = tmp_path / "synthetic-cpu-framework.py"
    script.write_text(FAKE)
    argv_for = cpu_embedding_worker._argv

    def fixture_argv(*args):
        argv = argv_for(*args)
        argv[argv.index("/worker.py") - 1] = str(script)
        return argv

    runtime = native_tokenizers.Runtime(
        Path(os.environ["SLAIF_CPU_V2_TEST_ROOT"]),
        Path(os.environ["SLAIF_CPU_V2_TEST_PACKAGES"]),
        "python3.12",
    )
    limits = cpu_embedding_worker.Policy(
        address_bytes=1024**3, cpu_seconds=30, lifetime_seconds=120
    )
    with monkeypatch.context() as patch:
        patch.setattr(cpu_embedding_worker, "_argv", fixture_argv)
        with query_embedding.ResidentQueryEncoder(*args, runtime, worker_policy=limits) as encoder:
            return encoder.encode_query("hello")


@pytest.fixture
def candidate(world, tmp_path, server, monkeypatch):  # noqa: F811
    original, setup, launch, reservation = world
    encoder_inputs = []
    actual_producer = producer._produce_enriched_overflow

    def observe_producer_inputs(*args, **kwargs):
        encoder_inputs.append(args[4:10])
        return actual_producer(*args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(producer, "_produce_enriched_overflow", observe_producer_inputs)
        witness = _produce_default(
            original,
            setup,
            launch,
            reservation,
            tmp_path,
            server,
            patch,
            "m_private_batch_publication",
            "private-batch-publication",
        )
    store = witness["store"]
    try:
        bundle_id = ingestion_store.publish(
            original["store"], store, original["metadata"], original["members"]
        )
        (args,) = encoder_inputs
        query = _observe_synthetic_cpu_query(args, tmp_path, monkeypatch)
        produced = witness["result"]
        deps = json.loads(produced.metadata)["dependencies"]
        assert query.space_id == deps["space_id"]
        assert query.definition_fingerprint == "sha256:" + deps["definition_fingerprint"]
        assert query.execution_fingerprint[7:] != produced.execution_fingerprint
        root = tmp_path / "private-publication"
        root.mkdir(mode=0o700)
        yield dict(
            originals=original["store"],
            derived=store,
            store_root=str(root),
            bundle_id=bundle_id,
            produced=produced,
            query=query,
            active_bundle_ids=(bundle_id,),
            withdrawn_revisions=(),
            owners=(
                enriched_snapshot_partitions.OwnerDeclaration(
                    witness["target"].chunk_id,
                    witness["setup_"]["journal_root"],
                    witness["plan2"].plan_bytes,
                    witness["builder80"],
                ),
            ),
            grants=v2.GRANTS_OK,
            restrictions=None,
            template_id=v2.TEMPLATE_ID,
            policy=v2.POLICY,
            runtime=RUNTIME,
            policy_observation=lambda: v2.POLICY,
        )
    finally:
        store.close()


@pytest.fixture
def construction_calls(monkeypatch):
    results, errors, budgets = [], [], []
    actual = construction.build_publish_enriched_data

    def observed(*args, **kwargs):
        budgets.append(kwargs["deadline_ms"])
        try:
            result = actual(*args, **kwargs)
        except construction.EnrichedConstructionError as error:
            errors.append(error)
            raise
        results.append(result)
        return result

    monkeypatch.setattr(construction, "build_publish_enriched_data", observed)
    return SimpleNamespace(results=results, errors=errors, budgets=budgets)


def test_publishes_actual_batch_and_reuses_verified_snapshot(
    candidate, construction_calls, monkeypatch
):
    def unexpected_worker(*args, **kwargs):
        pytest.fail("the publication test reached a worker start")

    monkeypatch.setattr(subprocess, "Popen", unexpected_worker)
    candidate = candidate | dict(withdrawn_revisions=("sha256:" + "1" * 64,))
    root = Path(candidate["store_root"])
    result = batch_publication.publish_enriched_batch(**candidate)
    assert construction_calls.results == [result]
    assert result is construction_calls.results[0]
    assert (result.row_count, result.partition_count, result.source_count) == (1, 1, 1)
    assert (result.state, result.execution_origin, result.qualification) == (
        "PUBLISHED_DATA",
        "VERIFIED_EXISTING_COMPLETE",
        "NOT_QUALIFIED",
    )
    snapshot = root / "snapshots" / result.snapshot_id[7:]
    core_path = snapshot / ".core.json"
    first_inode = core_path.stat().st_ino
    core = core_path.read_bytes()
    query, produced = candidate["query"], candidate["produced"]
    embedding = json.loads(core)["embedding"]
    assert embedding["space_id"] == query.space_id
    assert embedding["definition_fingerprint"] == query.definition_fingerprint
    assert embedding["query_policy_fingerprint"] == query.query_policy_id
    assert embedding["query_execution_fingerprint"] == query.execution_fingerprint[7:]
    assert embedding["corpus_execution_fingerprints"] == [produced.execution_fingerprint]
    assert embedding["precision_qualification_ref"] is None

    reused = batch_publication.publish_enriched_batch(**candidate)
    assert reused == result and reused is construction_calls.results[1]
    assert len(construction_calls.results) == 2
    assert core_path.stat().st_ino == first_inode and core_path.read_bytes() == core
    assert list((root / "snapshots").iterdir()) == [snapshot]
    assert not (root / "current.json").exists()

    reopened = raw_snapshot_directory.load_enriched_directory(
        **{
            key: candidate[key]
            for key in (
                "originals",
                "derived",
                "store_root",
                "owners",
                "grants",
                "restrictions",
                "template_id",
                "policy",
                "runtime",
                "policy_observation",
            )
        },
        snapshot_id=result.snapshot_id,
    )
    assert reopened.core_bytes == core
    assert reopened.membership.withdrawn_revisions == candidate["withdrawn_revisions"]
    (row,) = reopened.row_map.rows
    (owner,) = candidate["owners"]
    assert row.batch_container_id == produced.batch.container_id
    assert row.bundle_container_id == candidate["bundle_id"]
    assert row.chunk_id == owner.chunk_id
    (reference,) = reopened.membership.references
    assert reference.plan_sha256 == hashlib.sha256(owner.plan_bytes).hexdigest()
    (part,) = reopened.partitions
    dense = vector_codec.decode(
        part.dense.container_bytes, part.dense.container_sha256, embedding_batch_store.POLICY
    )
    assert dense.matrix.tobytes() == produced.batch.matrix.tobytes()


def _different_synthetic_cpu_identity(query, field, value):
    """Bound mismatch fixture with coherent CPU execution fields and a distinct identity."""
    record = json.loads(query.execution_record)
    record[field] = record["worker"][field] = value
    return replace(
        query,
        space_id=record["space"],
        definition_fingerprint=record["definition"],
        intended_execution_fingerprint=schema.fingerprint(
            dict(
                version=schema.FINGERPRINT_VERSION,
                kind="embedding-execution",
                space=record["definition"],
                device="cpu",
                dtype="fp32",
            )
        ),
        execution_record=json.dumps(record, sort_keys=True, separators=(",", ":")).encode(),
        execution_fingerprint=schema.fingerprint(
            {"kind": "isolated-cpu-embedding-execution-v2", **record}
        ),
    )


def test_preparation_refusals_leave_namespace_empty(
    candidate, construction_calls, tmp_path, monkeypatch
):
    produced, query = candidate["produced"], candidate["query"]
    root = Path(candidate["store_root"])

    def refused(**changes):
        with pytest.raises(batch_publication.PreparationRefused) as caught:
            batch_publication.publish_enriched_batch(**(candidate | changes))
        assert str(caught.value) == "enriched batch publication preparation refused"
        assert caught.value.__suppress_context__
        assert construction_calls.budgets == []
        assert list(root.iterdir()) == []

    refused(query=_different_synthetic_cpu_identity(query, "space", "a" * 64))
    refused(query=_different_synthetic_cpu_identity(query, "definition", "sha256:" + "b" * 64))
    refused(query=replace(query, execution_fingerprint="sha256:" + produced.execution_fingerprint))
    refused(query=SimpleNamespace(**vars(query)))
    refused(produced=SimpleNamespace(**vars(produced)))
    refused(produced=replace(produced, output_ref="sha256:" + "c" * 64))
    refused(produced=replace(produced, job_id="sha256:" + "d" * 64))
    refused(produced=replace(produced, execution_fingerprint="e" * 64))
    refused(produced=replace(produced, batch=replace(produced.batch, metadata=b"{}")))
    refused(deadline_ms=True)

    # The incompatible policy case has a valid durable vector container and job ID.
    store = candidate["derived"]
    stored = store.load(produced.batch.container_id)
    metadata = json.loads(produced.metadata)
    metadata["dependencies"]["representation_policy_fingerprint"] = "f" * 64
    encoded = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode()
    incompatible_id = embedding_batch_store.publish(store, encoded, stored.members[0].data)
    incompatible = embedding_batch_store.load(store, incompatible_id, encoded)
    spec = embedding_batch_plan._assemble(
        "prepare", metadata["dependencies"], metadata["rows"], ()
    ).spec
    refused(
        produced=replace(
            produced,
            metadata=encoded,
            batch=incompatible,
            output_ref="sha256:" + incompatible_id,
            job_id=spec.job_id,
        )
    )

    # The other private store contains the approved bundle and lacks the produced batch.
    bundle = ingestion_store.load(candidate["originals"], store, candidate["bundle_id"])
    refused(withdrawn_revisions=(bundle.revision.revision_id,))
    missing_root = tmp_path / "missing-batch"
    missing_root.mkdir(mode=0o700)
    with derived_store.Store(missing_root) as other:
        assert (
            ingestion_store.publish(
                candidate["originals"], other, bundle.metadata_json, bundle.members
            )
            == candidate["bundle_id"]
        )
        refused(derived=other)

    actual_load = ingestion_store.load
    now = [10.0]

    def late_bundle(*args):
        result = actual_load(*args)
        now[0] += 1
        return result

    with monkeypatch.context() as patch:
        patch.setattr(batch_publication, "time", SimpleNamespace(monotonic=lambda: now[0]))
        patch.setattr(ingestion_store, "load", late_bundle)
        refused(deadline_ms=500)

    interruption = KeyboardInterrupt()

    def interrupted(*args):
        raise interruption

    monkeypatch.setattr(ingestion_store, "load", interrupted)
    with pytest.raises(KeyboardInterrupt) as caught:
        batch_publication.publish_enriched_batch(**candidate)
    assert caught.value is interruption
    assert construction_calls.budgets == []
    assert list(root.iterdir()) == []


def test_stale_owner_refusal_is_the_exact_construction_error(
    candidate, construction_calls, monkeypatch
):
    root = Path(candidate["store_root"])
    now = [10.0]
    actual_load = ingestion_store.load

    def elapsed_bundle(*args):
        bundle = actual_load(*args)
        now[0] += 0.125
        return bundle

    monkeypatch.setattr(batch_publication, "time", SimpleNamespace(monotonic=lambda: now[0]))
    monkeypatch.setattr(ingestion_store, "load", elapsed_bundle)
    with pytest.raises(construction.EnrichedConstructionError) as caught:
        batch_publication.publish_enriched_batch(
            **(
                candidate
                | dict(
                    policy_observation=lambda: v2.POLICY_OTHER,
                    deadline_ms=30000,
                )
            )
        )
    assert caught.value is construction_calls.errors[0]
    assert construction_calls.budgets == [29875]
    assert caught.value.stage == "files"
    assert caught.value.candidate_snapshot_id is None
    assert not caught.value.publication_attempted
    assert not caught.value.publication_may_exist
    assert not caught.value.selection_attempted
    assert list(root.iterdir()) == []


def test_post_rename_uncertainty_is_the_exact_construction_error(
    candidate, construction_calls, monkeypatch
):
    root = Path(candidate["store_root"])
    snapshots = root / "snapshots"
    snapshots.mkdir(mode=0o700)
    inode = snapshots.stat().st_ino
    actual_rename = raw_snapshot_publication._rename_noreplace
    actual_fsync = os.fsync
    renamed = []

    def observed_rename(parent, old, new):
        actual_rename(parent, old, new)
        renamed.append(new)

    def scoped_flush_failure(fd):
        st = os.fstat(fd)
        if renamed and stat.S_ISDIR(st.st_mode) and st.st_ino == inode:
            raise OSError(errno.EIO, "synthetic snapshot directory flush failure")
        return actual_fsync(fd)

    monkeypatch.setattr(raw_snapshot_publication, "_rename_noreplace", observed_rename)
    monkeypatch.setattr(os, "fsync", scoped_flush_failure)
    with pytest.raises(construction.EnrichedConstructionError) as caught:
        batch_publication.publish_enriched_batch(**candidate)
    assert caught.value is construction_calls.errors[0]
    assert len(construction_calls.budgets) == 1
    assert caught.value.stage == "publication"
    assert caught.value.publication_attempted
    assert caught.value.publication_may_exist
    assert not caught.value.selection_attempted
    assert caught.value.candidate_snapshot_id == "sha256:" + renamed[0]
    assert (snapshots / renamed[0] / ".core.json").is_file()
    assert not (root / "current.json").exists()
