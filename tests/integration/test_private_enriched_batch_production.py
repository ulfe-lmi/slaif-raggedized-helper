"""Offline batch production with real store, owner, journal and publication contracts."""

from contextlib import closing
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

import test_contextualization_owned_reuse as annotation
from test_embedding_artifacts import setup_tree, write_config
from test_enriched_gpu_embedding_producer_composition import (
    _LAUNCH_KEYS,
    _expected_matrix,
    _harness,
    _worker_args,
)
from test_enriched_replacement_owner_handoff_composition import _expected_row, _rendered
from test_gpu_worker_launch import _prepared_fixture
from test_native_tokenizers import make_native
from test_private_enriched_batch_publication import _observe_synthetic_cpu_query
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401
from test_retrieval_representation_composition import make_bundle

from slaif_raggedized_helper import (
    derived_store,
    embedding_artifacts,
    embedding_batch_store,
    embedding_job_journal,
    enriched_embedding_batch_plan,
    enriched_snapshot_partitions,
    gpu_embedding_producer as producer,
    gpu_worker_protocol as wire,
    ingestion_store,
    isolated_gpu_embedding,
    jobs,
    native_tokenizers,
    private_enriched_batch_production as production,
    private_enriched_batch_publication as publication,
    provenance_records as provenance,
    raw_snapshot_directory,
    retrieval_representation,
    schema,
)
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest


def _complete_owner(bundle, target, derived, root, server, observe, index):
    registry = provenance.Registry((bundle.revision,), (bundle.dependency,), bundle.blocks)
    builder = annotation.make_builder(registry, model=annotation.MODEL_ROUTE)
    _, plan = annotation._plan_for(
        builder, bundle.revision, bundle.dependency.extraction_id, bundle.blocks, target
    )
    support = annotation._widest_source_fragment(target)
    context = annotation._grounded_context(support)
    peer = server(
        annotation._completed_scenario(
            [
                annotation._message_item(
                    f"m_private_batch_{index}",
                    annotation._annotation_json(context, [support.block_id], needs_review=False),
                )
            ]
        )
    )
    generator, _ = annotation.make_generator(peer.url)
    with annotation._dispatch(
        root,
        plan.plan_bytes,
        builder,
        generator,
        rev_a=bundle.revision,
        registry=registry,
        blocks=bundle.blocks,
        target=target,
    ) as outcome:
        assert outcome.status == "RUNNING"
        with outcome.publish(derived):
            pass

    request = enriched_embedding_batch_plan.OwnerRequest(
        journal_root=root,
        plan_bytes=plan.plan_bytes,
        builder=builder,
        original=bundle.revision,
        registry=registry,
        approved_blocks=bundle.blocks,
        target=target,
        grants=annotation.GRANTS_OK,
        restrictions=None,
        template_id=annotation.TEMPLATE_ID,
        policy=annotation.POLICY,
        runtime=None,
        policy_observation=observe,
        store=derived,
    )
    return request, peer


@pytest.fixture
def batch_inputs(tmp_path, server, monkeypatch):
    paths, native, make = make_native(tmp_path)
    root = tmp_path / "input"
    root.mkdir()
    raw = (
        b"# Pumps\n\nhello world. hello world.\n\n# Valves\n\nsecond paragraph. second paragraph.\n"
    )
    (root / "source.md").write_bytes(raw)
    source = dict(
        logical_id="guide",
        relative_path="source.md",
        display_uri="urn:owned-guide",
        corpus="ctx",
        access_labels=["internal"],
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="text/markdown",
        version="1",
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
    )
    (source,) = parse_manifest(
        json.dumps(dict(schema_version=1, sources=[source])).encode()
    ).sources

    model = tmp_path / "model"
    manifest = setup_tree(model)
    write_config(model, manifest, "tokenizer", paths[0].read_bytes())
    original_inventory = embedding_artifacts.verify_artifacts(json.dumps(manifest).encode(), model)
    files = {item.role: item for item in original_inventory.files}
    token = native_tokenizers.Definition(
        model / "tokenizer.json",
        files["tokenizer"].sha256,
        "0.21.4",
        "bge_representation",
        original_inventory.model_revision,
        "identity",
    )
    definition = schema.EmbeddingDefinition(
        model_name="BAAI/bge-m3",
        checkpoint_revision=original_inventory.model_revision,
        checkpoint_sha256=files["weights"].sha256,
        tokenizer_revision=original_inventory.model_revision,
        pooling="cls",
        dimensions=1024,
    )

    scope = SimpleNamespace(policy=annotation.POLICY, observations=[], boundaries=[])

    def observe():
        scope.observations.append(scope.policy)
        return scope.policy

    def authorize(plan_bytes, boundary):
        scope.boundaries.append((boundary, plan_bytes))
        return "a" * 64

    store_root = annotation._store_root(tmp_path, "shared")
    with (
        closing(OriginalStore(tmp_path / "original")) as originals,
        derived_store.Store(store_root) as derived,
    ):
        revision = originals.admit(root, source)
        definitions = make(paths[0], "bge_body"), token, make(paths[1], "reranker_pair")
        metadata, members, _, _ = make_bundle(originals, revision, definitions, native)
        bundle_id = ingestion_store.publish(originals, derived, metadata, members)
        bundle = ingestion_store.load(originals, derived, bundle_id)
        (pump,) = (chunk for chunk in bundle.chunks if "hello world." in chunk.text)
        (valve,) = (chunk for chunk in bundle.chunks if "second paragraph." in chunk.text)
        # Caller-approved order differs from ingestion order.
        targets = (valve, pump)
        assert tuple(chunk.chunk_id for chunk in bundle.chunks) != tuple(
            target.chunk_id for target in targets
        )
        requests, peers = zip(
            *(
                _complete_owner(
                    bundle,
                    target,
                    derived,
                    annotation._journal_root(tmp_path, f"annotation-{index}"),
                    server,
                    observe,
                    index,
                )
                for index, target in enumerate(targets)
            ),
            strict=True,
        )
        prepared, reservation = _prepared_fixture(tmp_path, monkeypatch)
        try:
            model_args = _worker_args(
                (
                    originals,
                    bundle.metadata_json,
                    bundle.members,
                    (),
                    json.dumps(manifest).encode(),
                    model,
                    definition,
                    token,
                    original_inventory.inventory_id,
                    native,
                )
            )[4:10]
            yield SimpleNamespace(
                bundle=bundle,
                store_root=store_root,
                prepared=prepared,
                peers=peers,
                scope=scope,
                model_args=model_args,
                args=dict(
                    originals=originals,
                    derived=derived,
                    bundle_id=bundle_id,
                    chunk_ids=tuple(target.chunk_id for target in targets),
                    requests=requests,
                    grants=annotation.GRANTS_OK,
                    restrictions=None,
                    template_id=annotation.TEMPLATE_ID,
                    policy=annotation.POLICY,
                    runtime=None,
                    policy_observation=observe,
                    authorization_provider=authorize,
                    manifest_bytes=model_args[0],
                    artifact_root=model,
                    embedding_definition=definition,
                    tokenizer_definition=token,
                    expected_inventory_id=model_args[4],
                    native_runtime=native,
                    launch_inputs=producer.LaunchInputs(*(prepared[key] for key in _LAUNCH_KEYS)),
                    reservation=reservation,
                    journal_root=annotation._journal_root(tmp_path, "embedding"),
                ),
            )
        finally:
            reservation.close()


@pytest.fixture
def encoder(tmp_path, monkeypatch):
    intercept, starts, descriptors = _harness(tmp_path)
    actual_encode = isolated_gpu_embedding.GPUTextEmbeddingSession.encode
    calls = []
    actual_popen = subprocess.Popen.__init__

    def gpu_only(process, argv, **kwargs):
        if "/worker.py" in argv and argv[argv.index("/worker.py") - 1].startswith("/proc/self/fd/"):
            return intercept(process, argv, **kwargs)
        return actual_popen(process, argv, **kwargs)

    def observe_encode(session, texts):
        calls.append(texts)
        return actual_encode(session, texts)

    with monkeypatch.context() as patch:
        patch.setattr(subprocess.Popen, "__init__", gpu_only)
        patch.setattr(isolated_gpu_embedding.GPUTextEmbeddingSession, "encode", observe_encode)
        try:
            yield SimpleNamespace(starts=starts, calls=calls)
        finally:
            for fd in descriptors:
                os.close(fd)


def _accepted(request, store):
    with jobs.AnnotationJournal(request.journal_root).verify_complete(request.plan_bytes) as owner:
        state = owner.read()[0]["events"][-1]["state"]
        assert state["status"] == "COMPLETE"
        output = owner.verified_output(store)
        (member,) = store.load(output.ref[7:]).members
        return state["job_id"], member.data


def _statuses(inputs, plan, metadata=None):
    with embedding_job_journal.Journal(inputs.args["journal_root"]).own(plan) as handle:
        states = [event["state"]["status"] for event in handle.read()[0]["events"]]
        output = handle.verified_output(inputs.args["derived"], metadata) if metadata else None
        return states, output


def test_produces_reloads_reuses_and_publishes(batch_inputs, encoder, tmp_path, monkeypatch):
    args = batch_inputs.args
    returned = []
    actual_produce = producer._produce_enriched

    def observe_result(*args, **kwargs):
        result = actual_produce(*args, **kwargs)
        returned.append(result)
        return result

    monkeypatch.setattr(producer, "_produce_enriched", observe_result)
    produced, owners = production.produce_enriched_batch(**args)
    assert produced is returned[0] and not produced.reused
    assert tuple(owner.chunk_id for owner in owners) == args["chunk_ids"]
    assert owners == tuple(
        enriched_snapshot_partitions.OwnerDeclaration(
            req.target.chunk_id, req.journal_root, req.plan_bytes, req.builder
        )
        for req in args["requests"]
    )
    assert encoder.starts == [1]
    boundaries = batch_inputs.scope.boundaries
    assert [name for name, _ in boundaries] == [
        "before_model",
        "before_encode",
        "before_publish",
        "before_complete",
    ]
    first_plan = boundaries[0][1]
    assert all(plan == first_plan for _, plan in boundaries)
    plan = json.loads(first_plan)
    metadata = json.loads(produced.metadata)
    assert plan["purpose"] == "prepare"
    assert metadata["rows"] == plan["rows"]
    assert produced.job_id == embedding_job_journal.make_spec(first_plan).job_id
    assert produced.output_ref == "sha256:" + produced.batch.container_id
    assert produced.execution_fingerprint == hashlib.sha256(produced.execution_record).hexdigest()
    isolated_gpu_embedding.validate_record(
        produced.execution_record, produced.native_runtime_record
    )
    assert metadata["dependencies"]["execution_fingerprint"] == produced.execution_fingerprint
    expected_texts = []
    expected_owners = {}
    for request, row in zip(args["requests"], metadata["rows"], strict=True):
        job_id, member = _accepted(request, args["derived"])
        target = request.target
        digest = hashlib.sha256(member).hexdigest()
        expected_owners[target.chunk_id] = (
            job_id,
            hashlib.sha256(request.plan_bytes).hexdigest(),
            digest,
        )
        text = _rendered(
            request.original.source.title,
            target.heading_path,
            json.loads(member)["context"],
            target.text,
        )
        expected_texts.append(text)
        count = native_tokenizers.count(
            args["tokenizer_definition"], args["native_runtime"], text
        ).count
        assert count <= 1024
        assert row == _expected_row(
            {"rev_a": batch_inputs.bundle.revision},
            target,
            batch_inputs.bundle.scope,
            digest,
            text,
            count,
            retrieval_representation.EnrichedPolicy(),
        )
    assert encoder.calls == [tuple(expected_texts)]
    expected = _expected_matrix(
        {"t": args["tokenizer_definition"], "runtime": args["native_runtime"]}, expected_texts
    )
    assert metadata["vector_payload_sha256"] == hashlib.sha256(expected).hexdigest()
    states, output = _statuses(batch_inputs, first_plan, produced.metadata)
    assert states == ["PENDING", "CLAIMED", "RUNNING", "COMPLETE"]
    assert output.ref == produced.output_ref

    boundaries.clear()
    batch_inputs.scope.observations.clear()
    with derived_store.Store(batch_inputs.store_root) as reopened:
        active = args | dict(
            derived=reopened,
            requests=tuple(replace(req, store=reopened) for req in args["requests"]),
        )
        fresh = embedding_batch_store.load(reopened, produced.batch.container_id, produced.metadata)
        assert fresh.matrix.tobytes() == expected
        reused, reused_owners = production.produce_enriched_batch(**active)
        assert reused is returned[1] and reused.reused
        assert (reused.job_id, reused.output_ref, reused.metadata) == (
            produced.job_id,
            produced.output_ref,
            produced.metadata,
        )
        assert (reused.execution_record, reused.native_runtime_record) == (
            produced.execution_record,
            produced.native_runtime_record,
        )
        assert reused_owners == owners
        assert boundaries == [("before_model", first_plan), ("before_reuse", first_plan)]
        assert batch_inputs.scope.observations
        assert encoder.starts == [1] and encoder.calls == [tuple(expected_texts)]

        query = _observe_synthetic_cpu_query(batch_inputs.model_args, tmp_path, monkeypatch)
        root = tmp_path / "snapshots"
        root.mkdir(mode=0o700)
        publication_inputs = {
            key: active[key]
            for key in (
                "originals",
                "derived",
                "grants",
                "restrictions",
                "template_id",
                "policy",
                "runtime",
                "policy_observation",
            )
        }
        published = publication.publish_enriched_batch(
            **publication_inputs,
            store_root=str(root),
            bundle_id=args["bundle_id"],
            produced=produced,
            query=query,
            active_bundle_ids=(args["bundle_id"],),
            withdrawn_revisions=(),
            owners=owners,
        )
        assert (published.state, published.row_count, published.partition_count) == (
            "PUBLISHED_DATA",
            2,
            1,
        )
        data = raw_snapshot_directory.load_enriched_directory(
            **publication_inputs,
            store_root=str(root),
            snapshot_id=published.snapshot_id,
            owners=owners,
        )
        assert {
            (row.chunk_id, row.bundle_container_id, row.batch_container_id)
            for row in data.row_map.rows
        } == {
            (chunk, args["bundle_id"], produced.batch.container_id) for chunk in args["chunk_ids"]
        }
        assert {
            data.row_map.rows[item.ordinal].chunk_id: (
                item.job_id,
                item.plan_sha256,
                item.member_sha256,
            )
            for item in data.membership.references
        } == expected_owners
        embedding = json.loads(data.core_bytes)["embedding"]
        assert embedding["query_execution_fingerprint"] == query.execution_fingerprint[7:]
        assert embedding["corpus_execution_fingerprints"] == [produced.execution_fingerprint]
        assert embedding["precision_qualification_ref"] is None
        assert not (root / "current.json").exists()
    assert all(peer.count("/v1/responses") == 1 for peer in batch_inputs.peers)
    args["reservation"].assert_owned()
    assert not list(Path(batch_inputs.prepared["staging_root"]).iterdir())


def test_preparation_refusals_precede_production(batch_inputs, tmp_path, monkeypatch):
    args = batch_inputs.args
    first, second = args["requests"]
    reached = []

    def unexpected_producer(*args, **kwargs):
        reached.append(True)
        pytest.fail("the preparation refusal reached production")

    monkeypatch.setattr(producer, "_produce_enriched", unexpected_producer)
    with derived_store.Store(batch_inputs.store_root) as other_handle:
        with derived_store.Store(annotation._store_root(tmp_path, "other")) as other_store:
            cases = (
                dict(bundle_id="sha256:" + args["bundle_id"]),
                dict(bundle_id="0" * 64),
                dict(chunk_ids=args["chunk_ids"][::-1]),
                dict(chunk_ids=(first.target.chunk_id,) * 2),
                dict(requests=(first, replace(second, target=first.target))),
                dict(
                    requests=(
                        replace(
                            first, target=first.target.model_copy(update={"text": "synthetic"})
                        ),
                        second,
                    )
                ),
                dict(requests=(replace(first, approved_blocks=()), second)),
                dict(requests=(replace(first, store=other_handle), second)),
                dict(requests=(replace(first, store=other_store), second)),
                dict(requests=(replace(first, grants=args["grants"].model_copy()), second)),
                dict(
                    grants=provenance.Grants(
                        schema_version=args["grants"].schema_version,
                        corpora=args["grants"].corpora,
                        versions=args["grants"].versions,
                        labels=(),
                    )
                ),
                dict(requests=(replace(first, policy=annotation.POLICY_OTHER), second)),
                dict(requests=(replace(first, policy_observation=None), second)),
                dict(policy_observation=None),
                dict(authorization_provider=None),
            )
            for changed in cases:
                with pytest.raises(production.PreparationRefused) as refused:
                    production.produce_enriched_batch(**(args | changed))
                assert str(refused.value) == "enriched batch production preparation refused"
    assert not reached and not batch_inputs.scope.boundaries


def test_row_preflight_uses_exact_wire_policy_before_bundle_work(batch_inputs, monkeypatch):
    args = batch_inputs.args
    launch = args["launch_inputs"]
    ids = args["chunk_ids"]
    assert len(ids) == len(args["requests"]) == 2
    nine = dict(
        chunk_ids=ids + tuple(f"sha256:{index:064x}" for index in range(7)),
        requests=args["requests"] + (args["requests"][0],) * 7,
    )
    bundle_reads = []
    load = ingestion_store.load

    def observe_load(originals, derived, bundle_id):
        bundle_reads.append((originals, derived, bundle_id))
        return load(originals, derived, bundle_id)

    def unexpected(*args, **kwargs):
        pytest.fail("the row preflight test reached COMPLETE or producer work")

    monkeypatch.setattr(ingestion_store, "load", observe_load)
    monkeypatch.setattr(production, "_verify_complete", unexpected)
    monkeypatch.setattr(producer, "_produce_enriched", unexpected)

    def assert_refused(**changes):
        with pytest.raises(
            production.PreparationRefused, match="^enriched batch production preparation refused$",
        ):
            production.produce_enriched_batch(**(args | changes))

    default = wire.Policy()
    assert default.max_rows == 8
    assert_refused(**nine, launch_inputs=replace(launch, wire_policy=default))
    assert_refused(launch_inputs=replace(launch, wire_policy=wire.Policy(max_rows=1)))
    assert_refused(launch_inputs=SimpleNamespace(wire_policy=default))
    assert_refused(launch_inputs=replace(launch, wire_policy=SimpleNamespace(max_rows=8)))
    for invalid in (True, 8.0, "8", 0, 129):
        malformed = wire.Policy()
        object.__setattr__(malformed, "max_rows", invalid)
        assert_refused(launch_inputs=replace(launch, wire_policy=malformed))
    assert bundle_reads == []

    # Nine passes this gate. The synthetic extra targets still fail real
    # bundle/request admission before any COMPLETE or producer work.
    assert_refused(**nine, launch_inputs=replace(launch, wire_policy=wire.Policy(max_rows=9)))
    assert bundle_reads == [(args["originals"], args["derived"], args["bundle_id"])]


def test_stale_policy_and_missing_complete_refuse_before_launch(
    batch_inputs, encoder, tmp_path, monkeypatch
):
    args = batch_inputs.args
    first, second = args["requests"]
    starts = []
    actual_prepare = producer._prepare

    def observe_prepare(*args, **kwargs):
        starts.append(True)
        return actual_prepare(*args, **kwargs)

    monkeypatch.setattr(producer, "_prepare", observe_prepare)
    batch_inputs.scope.policy = annotation.POLICY_OTHER
    with pytest.raises(production.PreparationRefused):
        production.produce_enriched_batch(**args)
    assert batch_inputs.scope.observations == [annotation.POLICY_OTHER]
    batch_inputs.scope.policy = annotation.POLICY
    empty = annotation._journal_root(tmp_path, "empty-annotation")
    with pytest.raises(production.PreparationRefused):
        production.produce_enriched_batch(
            **(args | dict(requests=(first, replace(second, journal_root=empty))))
        )
    assert not (empty / jobs.JOURNAL_DIR).exists()
    with jobs.AnnotationJournal(empty).own(second.plan_bytes) as pending:
        before = pending.read()
        assert before[0]["events"][-1]["state"]["status"] == "PENDING"
    with pytest.raises(production.PreparationRefused):
        production.produce_enriched_batch(
            **(args | dict(requests=(first, replace(second, journal_root=empty))))
        )
    with jobs.AnnotationJournal(empty).own(second.plan_bytes) as pending:
        assert pending.read() == before
    assert not starts and not encoder.starts and not encoder.calls
    assert not batch_inputs.scope.boundaries
    assert all(peer.count("/v1/responses") == 1 for peer in batch_inputs.peers)


@pytest.mark.parametrize("stage", ["missing", "changed"])
def test_authority_refusal_has_zero_encode(batch_inputs, encoder, stage):
    args = batch_inputs.args
    authorize = args["authorization_provider"]

    def current(plan, boundary):
        initial = authorize(plan, boundary)
        if stage == "missing":
            return None
        return "b" * 64 if boundary == "before_encode" else initial

    with pytest.raises(producer.ProducerRefused) as refused:
        production.produce_enriched_batch(**(args | dict(authorization_provider=current)))
    assert str(refused.value) == "GPU producer refused"
    assert producer.pending_cleanup(refused.value) is None
    observed = batch_inputs.scope.boundaries
    if stage == "missing":
        assert [name for name, _ in observed] == ["before_model"] and not encoder.starts
        assert not list(args["journal_root"].iterdir())
    else:
        assert [name for name, _ in observed] == ["before_model", "before_encode"]
        assert encoder.starts == [1]
        assert _statuses(batch_inputs, observed[0][1])[0] == [
            "PENDING",
            "CLAIMED",
            "RUNNING",
            "FAILED",
        ]
    assert not encoder.calls
    assert not list(Path(batch_inputs.prepared["staging_root"]).iterdir())
    args["reservation"].assert_owned()


@pytest.mark.parametrize("kind", ["refusal", "interrupt"])
def test_failed_encode_preserves_uncertainty_and_retained_cleanup(
    batch_inputs, encoder, monkeypatch, kind
):
    """The encode-entry and native drain faults retain the actual cleanup owner."""
    args = batch_inputs.args
    encode_error = (
        KeyboardInterrupt("synthetic encode interruption")
        if kind == "interrupt"
        else OSError("synthetic encode fault")
    )
    expected_error = KeyboardInterrupt if kind == "interrupt" else producer.ProducerRefused
    started, forwarded = [], []
    actual_produce = producer._produce_enriched

    def observe_refusal(*args, **kwargs):
        try:
            return actual_produce(*args, **kwargs)
        except expected_error as error:
            forwarded.append(error)
            raise

    def failed_encode(session, texts):
        started.append(texts)
        raise encode_error

    def failed_native_drain(session):
        raise OSError("synthetic native drain fault")

    cleanup = None
    try:
        with monkeypatch.context() as patch:
            worker_session = isolated_gpu_embedding.GPUTextEmbeddingSession
            patch.setattr(worker_session, "encode", failed_encode)
            patch.setattr(worker_session, "_drain", failed_native_drain)
            patch.setattr(producer, "_produce_enriched", observe_refusal)
            with pytest.raises(expected_error) as raised:
                production.produce_enriched_batch(**args)
            cleanup = producer.pending_cleanup(raised.value)
            assert len(forwarded) == 1 and raised.value is forwarded[0]
            if kind == "interrupt":
                assert raised.value is encode_error
            else:
                assert raised.value.owner is cleanup and raised.value.pending
                assert str(raised.value) == "GPU producer refused"
            assert cleanup is not None
            assert cleanup.session is not None and cleanup.worker is None
            assert cleanup.lease is not None
            cleanup.lease.lease.assert_owned()
            assert cleanup.lease.read()[0]["events"][-1]["state"]["status"] == "UNKNOWN_COMPLETION"
            assert encoder.starts == [1] and len(started) == 1
            assert [name for name, _ in batch_inputs.scope.boundaries] == [
                "before_model",
                "before_encode",
            ]
            args["reservation"].assert_owned()
    finally:
        if cleanup is not None:
            cleanup.close()
    assert producer.pending_cleanup(raised.value) is None
    assert not list(Path(batch_inputs.prepared["staging_root"]).iterdir())
