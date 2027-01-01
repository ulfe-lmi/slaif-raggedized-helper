"""A fitting authored PDF from checked annotation through selected readback.

The PDF and tokenizer backends run locally during fixture preparation. A
disposable peer and fixed counter supply annotation data. The producer and
publisher use the real stores and lifecycle with synthetic encoder backends.
"""

from contextlib import closing
from copy import copy
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import (
    embedding_artifacts,
    embedding_batch_store,
    embedding_job_journal,
    gpu_embedding_producer,
    ingestion_store,
    native_tokenizers,
    private_document_batch_owner,
    private_enriched_batch_production as production,
    private_enriched_batch_publication as publication,
    private_online_serving_document_packet as document_packet,
    private_online_serving_job_batch_file as batch_file,
    private_online_serving_job_batch_wire as batch_wire,
    private_online_serving_job_inputs as job_inputs,
    private_online_serving_operator_input as operator_input,
    raw_snapshot_directory,
    raw_snapshot_selection as selection,
    retrieval_representation,
)
from slaif_raggedized_helper.derived_store import Member, Store
from slaif_raggedized_helper.private_online_serving_annotation_authority import (
    read_approved_serving_annotation_authority,
)
from slaif_raggedized_helper.source_admission import OriginalStore
from test_contextualization_command_input import _write_private
from test_contextualization_native_page_inputs import (
    authored_pdf,  # noqa: F401 - dependency of pinned_pdf
    compare_offline,
    pdf_stores,  # noqa: F401 - local PDF and tokenizer fixture
    pinned_pdf,  # noqa: F401 - independent native page comparison
)
from test_contextualization_owned_reuse import _journal_root
from test_embedding_artifacts import write_config
from test_enriched_gpu_embedding_producer_composition import _LAUNCH_KEYS, _expected_matrix
from test_enriched_replacement_owner_handoff_composition import _expected_row, _rendered
from test_gpu_worker_launch import _prepared_fixture
from test_private_enriched_batch_production import (
    _accepted,
    encoder,  # noqa: F401 - controlled producer worker
)
from test_private_enriched_batch_publication import _observe_synthetic_cpu_query
from test_private_native_annotation_journey import (
    _guard_transport,
    native_document,  # noqa: F401 - protected document approval
    native_peer,  # noqa: F401 - disposable annotation peer
)
from test_private_online_serving_document_annotation import (
    PROMPT_COUNT,
    RESPONSES_PATH,
    _journal,
    _run,
)
from test_private_online_serving_operator_input import app_data, declaration  # noqa: F401
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401


@pytest.fixture
def alternate_bundle(pinned_pdf, pdf_stores):  # noqa: F811 - imported fixtures
    args, bundle, pin = pinned_pdf
    original_root, derived_root, bundle_id, target_id = args
    # A distinct stored container has the same validated PDF, native records
    # and target. The receipts member differs only in JSON whitespace.
    members = tuple(
        Member(name, data + b"\n" if name == "receipts" else data)
        for name, data in bundle.members
    )
    with closing(OriginalStore(original_root)) as originals, Store(derived_root) as derived:
        alternate_id = derived.publish(bundle.metadata_json, members)
        assert alternate_id != bundle_id
        assert ingestion_store.load(originals, derived, alternate_id) == bundle
    alternate_args = (original_root, derived_root, alternate_id, target_id)
    alternate_pin = compare_offline(alternate_args, pdf_stores[3])
    assert alternate_pin != pin
    return alternate_args, alternate_pin


@pytest.fixture
def completed_native(native_document, native_peer, monkeypatch):  # noqa: F811
    document, bundle, pin = native_document
    peer, config = native_peer
    receipt = _run(document, config, lambda *_: PROMPT_COUNT, native_page_sha256=pin)
    assert receipt.result == receipt.durable_status == "COMPLETE"
    assert receipt.count_invocations == receipt.adapter_invocations == 1
    assert receipt.store_cleanup == "clean"
    assert peer.paths == [RESPONSES_PATH]
    journal = _journal(document)
    args, target, plan, approval = document
    original_root, derived_root, bundle_id, _ = args
    with closing(OriginalStore(original_root)) as originals, Store(derived_root) as derived:
        end = time.monotonic() + 25.0
        with monkeypatch.context() as guards:
            _guard_transport(guards)
            prepared = private_document_batch_owner.prepare_document_batch_owner(
                *args, approval=approval, borrow_store=lambda _: derived,
                end=end, native_page_sha256=pin,
            )
        request = prepared.request
        assert request.plan_bytes == plan.plan_bytes
        assert request.target == target
        assert request.builder._native_page.native_page_sha256 == pin
        authority = prepared.authority
        yield dict(
            originals=originals,
            derived=derived,
            bundle_id=bundle_id,
            chunk_ids=(target.chunk_id,),
            requests=(request,),
            grants=authority.grants,
            restrictions=authority.restrictions,
            template_id=authority.template_id,
            policy=authority.policy,
            runtime=authority.runtime,
            policy_observation=prepared.policy_observation,
        ), bundle, receipt, authority
    assert _journal(document) == journal
    assert peer.paths == [RESPONSES_PATH]


@pytest.fixture
def published_native(
    completed_native, pdf_stores, encoder, tmp_path, monkeypatch,  # noqa: F811
):
    with monkeypatch.context() as guards:
        _guard_transport(guards)
        published = _produce_and_publish(completed_native, pdf_stores[3], encoder, tmp_path, guards)
    yield published
    with embedding_job_journal.Journal(published.journal).own(published.plan_bytes) as journal:
        assert journal.read() == published.journal_state
        assert journal.verified_output(published.stores[1], published.metadata) == published.output
    assert encoder.starts == [1] and encoder.calls == [(published.rendered,)]


def _produce_and_publish(completed_native, profile, producer_encoder, tmp_path, monkeypatch):
    args, bundle, receipt, authority = completed_native
    (request,) = args["requests"]
    target = request.target
    assert bundle.pages == ((1, "native_text"), (2, "native_text"))
    assert args["originals"].read_original(bundle.revision.revision_id).startswith(b"%PDF-")
    setup, reservation = _prepared_fixture(tmp_path, monkeypatch)
    with closing(reservation):
        artifact_root = Path(setup["artifact_root"])
        manifest = json.loads(setup["manifest"])
        tokenizer_bytes = profile.bge_representation.artifact.read_bytes()
        write_config(artifact_root, manifest, "tokenizer", tokenizer_bytes)
        manifest_bytes = json.dumps(manifest).encode()
        inventory = embedding_artifacts.verify_artifacts(manifest_bytes, artifact_root)
        tokenizer = replace(setup["tokenizer"], sha256=profile.bge_representation.sha256)
        definition = setup["definition"]
        native_runtime = profile.native_runtime
        journal_root = _journal_root(tmp_path, "embedding")
        model_args = (
            manifest_bytes, artifact_root, definition, tokenizer, inventory.inventory_id,
            native_runtime,
        )
        launch_inputs = gpu_embedding_producer.LaunchInputs(*(setup[key] for key in _LAUNCH_KEYS))
        # Production is a separate operation from preparing the owner. Its
        # observer gives each checked read at most five seconds within the
        # operation's fixed end while the producer rebuilds the launch plan.
        production_end = time.monotonic() + 75.0
        boundaries = []

        def authorize(plan_bytes, boundary):
            assert time.monotonic() < production_end
            boundaries.append((boundary, plan_bytes))
            return "a" * 64

        def observe():
            return authority.bind(min(production_end, time.monotonic() + 5.0))()

        operation = args | dict(
            requests=(replace(request, policy_observation=observe),),
            policy_observation=observe,
        )
        produced, owners = production.produce_enriched_batch(
            **operation,
            authorization_provider=authorize,
            manifest_bytes=manifest_bytes,
            artifact_root=artifact_root,
            embedding_definition=definition,
            tokenizer_definition=tokenizer,
            expected_inventory_id=inventory.inventory_id,
            native_runtime=native_runtime,
            launch_inputs=launch_inputs,
            reservation=reservation,
            journal_root=journal_root,
        )
        (owner,) = owners
        assert (owner.chunk_id, owner.journal_root, owner.plan_bytes, owner.builder) == (
            target.chunk_id, request.journal_root, request.plan_bytes, request.builder,
        )
        assert producer_encoder.starts == [1] and not produced.reused
        plan_bytes = boundaries[0][1]
        assert boundaries == [
            (boundary, plan_bytes)
            for boundary in ("before_model", "before_encode", "before_publish", "before_complete")
        ]
        job_id, member = _accepted(request, args["derived"])
        member_sha = sha256(member).hexdigest()
        assert (job_id, member_sha) == (receipt.job_id, receipt.member_sha256)
        text = _rendered(
            bundle.revision.source.title, target.heading_path, json.loads(member)["context"],
            target.text,
        )
        assert producer_encoder.calls == [(text,)]
        count = native_tokenizers.count(tokenizer, native_runtime, text).count
        expected_row = _expected_row(
            {"rev_a": bundle.revision}, target, bundle.scope, member_sha, text, count,
            retrieval_representation.EnrichedPolicy(),
        )
        metadata = json.loads(produced.metadata)
        assert metadata["rows"] == json.loads(plan_bytes)["rows"] == [expected_row]
        stored = embedding_batch_store.load(
            args["derived"], produced.batch.container_id, produced.metadata,
        )
        expected_matrix = _expected_matrix({"t": tokenizer, "runtime": native_runtime}, [text])
        assert stored.matrix.tobytes() == expected_matrix
        assert metadata["vector_payload_sha256"] == sha256(expected_matrix).hexdigest()
        with embedding_job_journal.Journal(journal_root).own(plan_bytes) as journal:
            journal_state = journal.read()
            assert [event["state"]["status"] for event in journal_state[0]["events"]] == [
                "PENDING", "CLAIMED", "RUNNING", "COMPLETE",
            ]
            output = journal.verified_output(args["derived"], produced.metadata)
            assert output.ref == produced.output_ref == "sha256:" + produced.batch.container_id
        reservation.assert_owned()
        assert not list(Path(setup["staging_root"]).iterdir())

    query = _observe_synthetic_cpu_query(model_args, tmp_path, monkeypatch)
    root = tmp_path / "snapshots"
    root.mkdir(mode=0o700)
    shared = {
        key: args[key] for key in (
            "originals", "derived", "grants", "restrictions", "template_id", "policy",
            "runtime",
        )
    }
    shared["policy_observation"] = authority.bind(time.monotonic() + 30.0)
    published = publication.publish_enriched_batch(
        **shared, store_root=str(root), bundle_id=args["bundle_id"], produced=produced,
        query=query, active_bundle_ids=(args["bundle_id"],), withdrawn_revisions=(), owners=owners,
    )
    assert (published.state, published.row_count, published.partition_count) == (
        "PUBLISHED_DATA", 1, 1,
    )
    data = raw_snapshot_directory.load_enriched_directory(
        **shared, store_root=str(root), snapshot_id=published.snapshot_id, owners=owners,
    )
    (row,) = data.row_map.rows
    assert (row.chunk_id, row.bundle_container_id, row.batch_container_id, row.batch_row) == (
        target.chunk_id, args["bundle_id"], produced.batch.container_id, 0,
    )
    (reference,) = data.membership.references
    assert reference.ordinal == 0
    assert (reference.job_id, reference.plan_sha256, reference.member_sha256) == (
        receipt.job_id, receipt.plan_sha256, receipt.member_sha256,
    )
    embedding = json.loads(data.core_bytes)["embedding"]
    assert embedding["query_execution_fingerprint"] == query.execution_fingerprint[7:]
    assert embedding["corpus_execution_fingerprints"] == [produced.execution_fingerprint]
    assert embedding["precision_qualification_ref"] is None
    assert not (root / "current.json").exists()

    return SimpleNamespace(
        data=data, stores=(args["originals"], args["derived"], str(root)), receipt=receipt,
        authority=authority, owners=owners, query=query, model_args=model_args,
        metadata=produced.metadata, vector=stored.matrix[0].tobytes(), rendered=text,
        journal=journal_root, plan_bytes=plan_bytes, journal_state=journal_state, output=output,
    )


def test_native_pdf_produces_durable_row_and_publishes(
    published_native, native_document, app_data, declaration, monkeypatch, tmp_path,  # noqa: F811
):
    document, _, pin = native_document
    _guard_transport(monkeypatch)
    _assert_selected_native_readback(
        document, pin, published_native, app_data, declaration, tmp_path,
    )


def _assert_selected_native_readback(
    document, pin, published, config_data, operator_declaration, tmp_path,
):
    receipt, published_data, stores = published.receipt, published.data, published.stores
    document_args, target, original_plan, approval = document
    original_root, derived_root, bundle_id, _ = document_args
    snapshot_root = stores[2]
    pointer_path = Path(snapshot_root) / "current.json"
    operator = tmp_path / "serving-operator"
    output = tmp_path / "serving-output"
    output.mkdir(mode=0o700)
    config_data["serving_store_roots"].update(
        originals=original_root, derived=derived_root, snapshots=snapshot_root,
    )
    config_data["generator"]["route"]["model"] = approval.model.name
    config_path = _write_private(operator, "config.json", json.dumps(config_data).encode())
    plan_path = str(operator / "plan.json")
    declaration_path = str(operator / "job.json")
    end = time.monotonic() + 25.0
    packet = document_packet.prepare_serving_document_packet(
        *document_args, approval=approval, declaration_path=declaration_path,
        plan_path=plan_path, config_path=config_path, output_root=str(output),
        end=end, native_page_sha256=pin,
    )
    assert not Path(plan_path).exists() and not Path(declaration_path).exists()
    assert packet.plan_bytes == original_plan.plan_bytes
    assert _write_private(operator, "plan.json", packet.plan_bytes) == plan_path
    assert _write_private(operator, "job.json", packet.declaration_bytes) == declaration_path

    raw, digest = batch_wire.prepare_serving_job_batch_wire((packet.reference,))
    batch_path = _write_private(operator, "batch.json", raw)
    batch = dict(path=batch_path, sha256=digest)
    references = batch_file.read_approved_serving_job_batch(batch_path, digest, end)
    assert references == (packet.reference,)
    (reference,) = references
    assert reference.declaration_path == declaration_path
    assert (reference.chunk_id, reference.bundle_id) == (target.chunk_id, bundle_id)
    assert reference.job_id == original_plan.job_id == approval.job_id == receipt.job_id
    assert reference.plan_sha256 == approval.plan_sha256 == receipt.plan_sha256
    assert reference.model == approval.model and reference.output_reserve == approval.output_reserve
    assert reference.journal_root == approval.journal_root
    assert reference.journal_identity == (approval.journal_device, approval.journal_inode)
    assert reference.native_page_sha256 == pin

    current = read_approved_serving_annotation_authority(
        approval.authority_path, approval.authority_sha256, end,
    )
    assert current is not None and current == published.authority
    authority = dict(
        grants=current.grants, restrictions=current.restrictions, template_id=current.template_id,
        policy=current.policy, runtime=current.runtime,
    )
    operator_declaration.update(
        expected_snapshot_id=published_data.snapshot_id, expected_generation=1,
    )
    prepared = operator_input.prepare(
        json.dumps(operator_declaration).encode(), config_path, startup_end=end,
    )
    inventory = job_inputs.prepare_serving_job_inventory(prepared, references, **authority)
    assert (inventory.snapshot_id, inventory.generation) == (published_data.snapshot_id, 1)
    assert inventory.end is end
    (owner,) = inventory.owners
    assert (owner.chunk_id, owner.journal_root, owner.plan_bytes) == (
        target.chunk_id, Path(approval.journal_root), original_plan.plan_bytes,
    )
    selected_inputs = dict(authority, owners=inventory.owners, policy_observation=current.bind(end))
    assert selection.read_selected_enriched_data(*stores, **selected_inputs) is None
    selected = selection.compare_and_select_enriched_data(
        *stores, inventory.snapshot_id, None, **selected_inputs,
    )
    reopened = selection.read_selected_enriched_data(*stores, **selected_inputs)
    assert reopened == selected
    pointer = reopened.pointer
    assert (pointer.snapshot_id, pointer.generation) == (
        inventory.snapshot_id, inventory.generation,
    )
    assert reopened.data.snapshot_id == inventory.snapshot_id
    (row,) = reopened.data.row_map.rows
    assert (row.revision_id, row.chunk_id, row.bundle_container_id) == (
        target.revision_id, target.chunk_id, bundle_id,
    )
    assert row == published_data.row_map.rows[0]
    (member,) = reopened.data.membership.references
    assert (member.ordinal, member.job_id, member.plan_sha256, member.member_sha256) == (
        row.ordinal, receipt.job_id, receipt.plan_sha256, receipt.member_sha256,
    )
    assert pointer_path.read_bytes() == pointer.pointer_bytes

    # The checked file admits the exact candidate bytes. Inventory preparation
    # checks the native pin against the actual bundle before any selection.
    wrong_pin = ("0" if pin[0] != "0" else "1") + pin[1:]
    wrong_reference = replace(reference, native_page_sha256=wrong_pin)
    raw, digest = batch_wire.prepare_serving_job_batch_wire((wrong_reference,))
    rejected_path = _write_private(operator, "wrong-pin.json", raw)
    mismatched = batch_file.read_approved_serving_job_batch(rejected_path, digest, end)
    assert mismatched == (wrong_reference,)
    with pytest.raises(
        job_inputs.ServingJobInputsRefused, match="^private serving job inputs refused$",
    ):
        job_inputs.prepare_serving_job_inventory(prepared, mismatched, **authority)
    assert pointer_path.read_bytes() == pointer.pointer_bytes
    assert selection.read_selected_enriched_data(*stores, **selected_inputs) == reopened
    return reopened, batch


def _assert_preparation_refusal(args, bundle, changed_request, tmp_path, monkeypatch):
    _guard_transport(monkeypatch)
    setup, reservation = _prepared_fixture(tmp_path, monkeypatch)
    launch_inputs = gpu_embedding_producer.LaunchInputs(*(setup[key] for key in _LAUNCH_KEYS))
    loaded, completed, forwarded = [], [], []
    actual_load = ingestion_store.load
    actual_verify = production._verify_complete
    marker = object()

    def unexpected(*args, **kwargs):
        pytest.fail("the binding refusal test reached the producer or authorization")

    def load(originals, derived, bundle_id):
        result = actual_load(originals, derived, bundle_id)
        loaded.append((originals, derived, bundle_id, result))
        return result

    def verify_complete(request, chunk, scope):
        actual_verify(request, chunk, scope)
        completed.append((request, chunk, scope))

    def observe_producer(
        originals, metadata, members, chunk_ids, manifest, artifact_root, embedding_definition,
        tokenizer_definition, expected_inventory_id, native_runtime, launch, *_owned, requests,
    ):
        forwarded.append((originals, metadata, members, chunk_ids, launch, requests))
        return marker

    def assert_loaded_bundle():
        (originals, derived, bundle_id, stored), = loaded
        assert originals is args["originals"] and derived is args["derived"]
        assert bundle_id == args["bundle_id"] and stored == bundle

    monkeypatch.setattr(ingestion_store, "load", load)
    monkeypatch.setattr(production, "_verify_complete", verify_complete)
    options = dict(
        authorization_provider=unexpected, manifest_bytes=setup["manifest"],
        artifact_root=setup["artifact_root"], embedding_definition=setup["definition"],
        tokenizer_definition=setup["tokenizer"], expected_inventory_id=setup["inventory_id"],
        native_runtime=None, launch_inputs=launch_inputs, reservation=reservation,
        journal_root=None,
    )
    with closing(reservation):
        with monkeypatch.context() as positive:
            positive.setattr(gpu_embedding_producer, "_produce_enriched", observe_producer)
            produced, (owner,) = production.produce_enriched_batch(**args, **options)
        assert produced is marker
        assert_loaded_bundle()
        (request,) = args["requests"]
        (verified, target, scope), = completed
        assert verified is request and target == request.target and scope == bundle.scope
        assert owner.builder is request.builder and owner.plan_bytes == request.plan_bytes
        (originals, metadata, members, chunk_ids, launch, requests), = forwarded
        assert originals is args["originals"]
        assert (metadata, members) == (bundle.metadata_json, bundle.members)
        assert chunk_ids is args["chunk_ids"] and requests is args["requests"]
        assert launch is launch_inputs

        loaded.clear()
        completed.clear()
        forwarded.clear()
        monkeypatch.setattr(gpu_embedding_producer, "_produce_enriched", unexpected)
        with pytest.raises(
            production.PreparationRefused, match="^enriched batch production preparation refused$",
        ) as caught:
            production.produce_enriched_batch(
                **(args | {"requests": (changed_request,)}), **options,
            )
        assert type(caught.value) is production.PreparationRefused
        assert_loaded_bundle()
        assert completed == forwarded == []
        reservation.assert_owned()


@pytest.mark.parametrize("binding_change", ["missing", "incorrect_pin"])
def test_native_binding_refuses_before_producer(
    completed_native, binding_change, tmp_path, monkeypatch,
):
    args, bundle, _, _ = completed_native
    (request,) = args["requests"]
    builder = copy(request.builder)
    pin = builder._native_page.native_page_sha256
    incorrect_pin = ("0" if pin[0] != "0" else "1") + pin[1:]
    builder._native_page = (
        None if binding_change == "missing"
        else replace(builder._native_page, native_page_sha256=incorrect_pin)
    )
    _assert_preparation_refusal(
        args, bundle, replace(request, builder=builder), tmp_path, monkeypatch,
    )


def test_independently_pinned_alternate_bundle_refuses_before_producer(
    alternate_bundle, completed_native, tmp_path, monkeypatch,
):
    args, bundle, _, _ = completed_native
    (request,) = args["requests"]
    alternate_args, pin = alternate_bundle
    builder = copy(request.builder)
    builder._native_page = replace(
        builder._native_page, bundle_id=alternate_args[2], native_page_sha256=pin,
    )
    assert builder._matches_native_page(bundle.revision, bundle.blocks, request.target)
    _assert_preparation_refusal(
        args, bundle, replace(request, builder=builder), tmp_path, monkeypatch,
    )
