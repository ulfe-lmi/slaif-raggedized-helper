"""Witness of the actual producer batch traversing the normal enriched
construction and immutable publication (PAR-011-ENRICHED-PRODUCER-PUBLICATION-WITNESS-A).

ONE actual durable batch from the bounded replacement producer joins the
two qualified native synthetic paths: the qualified controlled v2
replacement-producer fixture over the measured default-budget source
shape (six nested 84-word headings, the 510-word body paragraph and the
separate small section, whose admitted body0 chunk renders 1035 native
tokens with the first 12 words as context and 1024 with the first word,
straddling the fixed default enriched budget of 1024), and the normal
enriched snapshot construction and immutable publication path:

- the producer's fixed private preparation runs the existing bounded
  source preflight and original-backed bundle/ordered chunk binding,
  the recovery route selects the fitted replacement (the fixed bounded
  rule's one halved cap), and the normal fixed producer publishes the
  actual durable batch with the verified COMPLETE replacement journal
  and its own published member: the exact row is independently
  recomputed from the selected accepted replacement, the batch carries
  the fixed default enriched representation policy fingerprint the
  normal construction admits (the 295-token synthetic budget hashes
  differently and is not the admitted identity), and the original
  evidence remains intact;
- that actual batch and the exact original ingestion bundle become
  the selected stored-batch inputs to
  ``raw_snapshot_construction.build_publish_enriched_data`` on the one
  shared derived store: the immutably published enriched snapshot has
  the expected selected original revision, exact original scope, the
  replacement owner's job and member, and the row correspondence; the
  vector identity and the lexical terms are independently checked from
  the same exact rendered replacement bytes; the actual published data
  is freshly reopened by the fixed enriched directory reader; the
  original source and the earlier accepted member retain their exact
  evidence; and the identical final directory is reused byte-stably
  with no new publication or namespace mutation;
- one bounded stale-owner control (a stale current policy
  observation) through that same normal joined publication path
  refuses before any selection or snapshot namespace change, with no
  tokenizer start and unaltered durable accepted evidence.

No copied or reconstructed vector file supplies batch authority: the
stored batch is the actual producer output on the one shared derived
store that also holds the accepted annotation and the ingestion
bundle, and every projection identity is independently recomputed from
the durable rendered bytes. All synthetic and offline: owned 127.0.0.1
loopback with a controlled generator response, the approved cached
native tokenizer fixture, and the repository's controlled synthetic
GPU-worker fixture (the only substitution is the staged /worker.py of
the GPU parent launch). No installed GPU, no real inference, no
deployed gateway, no representative data or release.  DHA NONE.
Baseline NOT_RUN.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_embedding_artifacts import setup_tree, write_config  # noqa: E402
from test_enriched_gpu_embedding_producer_composition import (  # noqa: E402
    _LAUNCH_KEYS,
    _expected_matrix,
    _harness,
    _worker_args,
)
from test_enriched_overflow_producer_composition import _req  # noqa: E402
from test_enriched_replacement_owner_handoff_composition import (  # noqa: E402
    ORIGINAL_CAP,
    REPLACEMENT_CAP,
    RUNTIME,
    _durable_evidence,
    _expected_row,
    _forbidden_session,
    _journal_dirs,
    _original_owned,
    _plan_args,
    _rendered,
    _replacement_plans,
    _wire_bodies,
)
from test_enriched_snapshot_file_builder_composition import econtext  # noqa: E402
from test_gpu_worker_launch import _prepared_fixture  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
from test_raw_snapshot_rows import enc  # noqa: E402
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_artifacts,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_job_journal,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_embedding_batch_plan as ebp,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import (  # noqa: E402
    gpu_embedding_producer as producer,
)
from slaif_raggedized_helper import (  # noqa: E402
    ingestion_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    jobs,
)
from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers as nt,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_construction as construction,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_directory as reader,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_file_builder as file_builder,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_files as files,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_lexical as rsl,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_manifest as manifest,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_publication as publication,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_row_builder as row_builder,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_rows as rrs,
)
from slaif_raggedized_helper import (  # noqa: E402
    retrieval_representation as rr,
)
from slaif_raggedized_helper import (  # noqa: E402
    schema,
)
from slaif_raggedized_helper import (  # noqa: E402
    technical_analyzer,
)
from slaif_raggedized_helper import (  # noqa: E402
    vector_codec,
)
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    OriginalStore,
    parse_manifest,
)


@pytest.fixture
def journey(tmp_path):
    """The measured default-budget source shape plus its revalidated
    ingestion bundle: the admitted body0 chunk's render straddles the
    fixed default enriched budget (1035 over, 1024 fitting)."""
    paths, runtime, make = make_native(tmp_path)
    defs = (
        make(paths[0], "bge_body"),
        make(paths[0], "bge_representation"),
        make(paths[1], "reranker_pair"),
    )
    root = tmp_path / "input"
    root.mkdir()
    raw = (
        "\n\n".join(
            "#" * level + " " + " ".join(f"h{level}word{i}" for i in range(84))
            for level in range(1, 7)
        )
        + "\n\n"
        + " ".join(f"body{i}" for i in range(510))
        + ".\n\n# Separate\n\nother original evidence remains available.\n"
    ).encode()
    (root / "source.md").write_bytes(raw)
    declaration = dict(
        logical_id="a",
        relative_path="source.md",
        display_uri="urn:owned-a",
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
        json.dumps(dict(schema_version=1, sources=[declaration])).encode()
    ).sources
    store = OriginalStore(tmp_path / "original")
    try:
        revision = store.admit(root, source)
        metadata, members, item, result = make_bundle(store, revision, defs, runtime)
        (target,) = (chunk for chunk in result.chunks if chunk.text.startswith("body0 "))
        model = tmp_path / "model"
        manifest_bytes = setup_tree(model)
        write_config(model, manifest_bytes, "tokenizer", paths[0].read_bytes())
        manifest_bytes = json.dumps(manifest_bytes).encode()
        inventory = embedding_artifacts.verify_artifacts(manifest_bytes, model)
        artifact_files = {x.role: x for x in inventory.files}
        definition = schema.EmbeddingDefinition(
            model_name="BAAI/bge-m3",
            checkpoint_revision=inventory.model_revision,
            checkpoint_sha256=artifact_files["weights"].sha256,
            tokenizer_revision=inventory.model_revision,
            pooling="cls",
            dimensions=1024,
        )
        tokenizer = nt.Definition(
            model / "tokenizer.json",
            artifact_files["tokenizer"].sha256,
            "0.21.4",
            "bge_representation",
            inventory.model_revision,
            "identity",
        )
        yield dict(
            store=store,
            rev_a=revision,
            registry=p.Registry((revision,), (item.dependency,), item.blocks),
            blocks=item.blocks,
            extraction_id=item.dependency.extraction_id,
            targets=(target,),
            metadata=metadata,
            members=members,
            manifest=manifest_bytes,
            root=model,
            d=definition,
            t=tokenizer,
            inventory=inventory.inventory_id,
            runtime=runtime,
        )
    finally:
        store.close()


@pytest.fixture
def world(journey, tmp_path, monkeypatch):
    """The measured over-default world plus the fixed launch inputs."""
    j = journey
    setup, reservation = _prepared_fixture(tmp_path, monkeypatch)
    setup.update(
        artifact_root=str(j["root"]),
        manifest=j["manifest"],
        definition=j["d"],
        tokenizer=j["t"],
        inventory_id=j["inventory"],
    )
    inputs = producer.LaunchInputs(*(setup[key] for key in _LAUNCH_KEYS))
    try:
        yield j, setup, inputs, reservation
    finally:
        reservation.close()


def final_core_of(staged_core_bytes):
    obj = json.loads(staged_core_bytes)
    obj["validation"] = {
        "state": "passed",
        "validator_fingerprint": publication.ENRICHED_VERIFICATION_FINGERPRINT,
    }
    return enc(obj)


def stable_stat(item):
    st = item.stat() if hasattr(item, "stat") else item
    return st.st_ino, st.st_mode, st.st_mtime_ns, st.st_ctime_ns


def _produce_default(
    j, setup, inputs, reservation, tmp_path, server, monkeypatch, item_prefix, name
):
    """The actual default-policy producer over the measured world.

    The canonical default enriched policy is the producer's own fixed
    selection: the measured 1035-token original render overflows it,
    the fitted replacement fits at 1024, and the actual durable batch
    carries the fixed default representation policy fingerprint.  The
    accepted annotation, the batch and (later) the ingestion bundle
    share one derived store."""
    intercept, starts, descriptors = _harness(tmp_path)
    setup_ = _original_owned(j, tmp_path, server, item_prefix, name=name)
    target = setup_["target"]
    rendered_orig = _rendered(
        j["rev_a"].source.title, target.heading_path, setup_["long_ctx"], target.text
    )
    rendered_repl = _rendered(
        j["rev_a"].source.title, target.heading_path, setup_["short_ctx"], target.text
    )
    try:
        builder80, _built2, plan2 = _replacement_plans(setup_)
        assert plan2.plan_bytes != setup_["plan1"].plan_bytes
        assert (
            jobs.make_spec(plan2.plan_bytes).job_id
            != jobs.make_spec(setup_["plan1"].plan_bytes).job_id
        )
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        direct_orig = nt.count(definition, runtime, rendered_orig)
        direct_repl = nt.count(definition, runtime, rendered_repl)
        default = rr.EnrichedPolicy()
        assert direct_orig.count > default.max_tokens >= direct_repl.count
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
        )
        observations = []

        def observe():
            observations.append(v2.POLICY)
            return v2.POLICY

        req = _req(j, setup_, observation=observe)
        args = _worker_args(_plan_args(j, [target.chunk_id]))
        boundaries, plan_bytes = [], []

        def trusted_test_authorization(data, boundary):
            assert type(data) is bytes
            boundaries.append(boundary)
            plan_bytes.append(data)
            return "a" * 64

        store = derived_store.Store(setup_["store_root"])
        try:
            with monkeypatch.context() as context:
                context.setattr(subprocess.Popen, "__init__", intercept)
                result = producer._produce_enriched_overflow(
                    *args,
                    inputs,
                    reservation,
                    store,
                    tmp_path,
                    trusted_test_authorization,
                    requests=(req,),
                    generator=setup_["generator"],
                )
            assert starts == [1]
            assert not result.reused and len(result.batch.row_ids) == 1
            assert boundaries == [
                "before_model",
                "before_encode",
                "before_publish",
                "before_complete",
            ]
            # The one over-default original and its one fitted
            # replacement: two annotation calls, the fixed bounded
            # rule halving the admitted cap once, the configured
            # identity preserved.
            assert setup_["srv"].count("/v1/responses") == 2
            bodies = _wire_bodies(setup_)
            assert [body["max_output_tokens"] for body in bodies] == [
                ORIGINAL_CAP,
                REPLACEMENT_CAP,
            ]
            for field in ("model", "input", "instructions", "temperature", "top_p", "text"):
                assert bodies[0][field] == bodies[1][field]
            assert observations and all(observed == v2.POLICY for observed in observations)
            durable = json.loads(result.metadata)
            rows = durable["rows"]
            assert len(rows) == 1
            # Independently recompute the exact row's counted
            # representation and annotation identity from the selected
            # accepted replacement under the canonical default policy.
            repl_envelope, repl_output, repl_bytes = _durable_evidence(
                setup_["journal_root"], plan2.plan_bytes, setup_["store_root"]
            )
            assert repl_envelope["events"][-1]["state"]["status"] == "COMPLETE"
            assert repl_output.ref != before_output.ref
            assert repl_bytes != before_bytes
            assert rows[0] == _expected_row(
                j,
                target,
                j["registry"].bind_chunk(target),
                hashlib.sha256(repl_bytes).hexdigest(),
                rendered_repl,
                direct_repl.count,
                default,
            )
            # The actual encoder request receipts are bound to the
            # durable vector payload of the replacement text.
            expected = _expected_matrix(j, [rendered_repl])
            assert result.batch.matrix.tobytes(order="C") == expected
            assert durable["vector_payload_sha256"] == hashlib.sha256(expected).hexdigest()
            # The cross-boundary identity witness: the batch carries
            # the fixed default enriched representation policy
            # fingerprint the normal construction admits.
            default_fp = ebp._enriched_policy_fingerprint(default, rr.BatchPolicy())
            assert durable["dependencies"]["representation_policy_fingerprint"] == default_fp
            # Verified completion of the producer's own job through the
            # actual durable typed journal and output reader, on the
            # captured authorized plan.
            states = []
            with embedding_job_journal.Journal(tmp_path).own(plan_bytes[0]) as handle:
                states = [entry["state"]["status"] for entry in handle.read()[0]["events"]]
                assert states == ["PENDING", "CLAIMED", "RUNNING", "COMPLETE"]
                assert handle.verified_output(store, result.metadata).ref == result.output_ref
            batch_id = result.output_ref.removeprefix("sha256:")
            assert batch_id == result.batch.container_id
            # The successful replacement leaves the original accepted
            # evidence intact: the exact saved envelope, accepted
            # output and member bytes.
            after_envelope, after_output, after_bytes = _durable_evidence(
                setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
            )
            assert (after_envelope, after_output, after_bytes) == (
                before_envelope,
                before_output,
                before_bytes,
            )
            v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])
            print("default_enriched_policy_fingerprint=" + default_fp, flush=True)
            return dict(
                setup_=setup_,
                target=target,
                rendered_orig=rendered_orig,
                rendered_repl=rendered_repl,
                builder80=builder80,
                plan2=plan2,
                direct_orig=direct_orig,
                direct_repl=direct_repl,
                before_envelope=before_envelope,
                before_output=before_output,
                before_bytes=before_bytes,
                repl_envelope=repl_envelope,
                repl_output=repl_output,
                repl_bytes=repl_bytes,
                result=result,
                batch_id=batch_id,
                store=store,
                req=req,
                starts=starts,
                descriptors=descriptors,
                states=states,
            )
        except Exception:
            store.close()
            raise
    finally:
        req.store.close()
        for fd in descriptors:
            os.close(fd)


def _release(pw):
    pw["store"].close()


def test_default_producer_batch_traverses_normal_construction_and_publication(
    world, tmp_path, server, monkeypatch
):
    """The actual durable default-stamped batch from the bounded
    replacement producer is accepted by the normal enriched snapshot
    construction and immutable publication path: the expected selected
    original revision, exact original scope, replacement owner job and
    member and row correspondence in the published snapshot, the
    independently recomputed vector and lexical identities from the
    same exact rendered replacement bytes, the fresh reopen of the
    actual published data, the intact original evidence, and the
    byte-stable reuse of the identical final directory."""
    j, setup, inputs, reservation = world
    pw = _produce_default(
        j, setup, inputs, reservation, tmp_path, server, monkeypatch, "m_ppw_pos", "ppw-pos"
    )
    try:
        target = pw["target"]
        setup_ = pw["setup_"]
        store = pw["store"]
        batch_id = pw["batch_id"]
        result = pw["result"]
        print("original_job_id=" + jobs.make_spec(setup_["plan1"].plan_bytes).job_id, flush=True)
        print("replacement_job_id=" + jobs.make_spec(pw["plan2"].plan_bytes).job_id, flush=True)
        print("batch_id=" + batch_id, flush=True)
        print("output_ref=" + result.output_ref, flush=True)
        print("metadata_sha256=" + hashlib.sha256(result.metadata).hexdigest(), flush=True)
        # The one shared derived store gains the exact original
        # ingestion bundle beside the accepted annotation and the
        # actual batch.
        bundle_id = ingestion_store.publish(j["store"], store, j["metadata"], j["members"])
        print("bundle_id=" + bundle_id, flush=True)
        # The bounded declaration over the actual stored batch
        # dependencies and the selected target's chunk policy; the
        # fixed default representation policy fingerprint is the
        # admitted identity.
        dependencies = json.loads(result.metadata)["dependencies"]
        declaration = dict(
            schema=1,
            kind="slaif-enriched-row-map-build-declaration-v1",
            space_id=dependencies["space_id"],
            definition_fingerprint="sha256:" + dependencies["definition_fingerprint"],
            representation_policy_fingerprint=dependencies["representation_policy_fingerprint"],
            chunk_policy_fingerprint=target.policy_id.removeprefix("sha256:"),
            normalization_policy_id=dependencies["normalization_policy_id"],
        )
        declaration_bytes = enc(declaration)
        context = econtext(
            space_id=declaration["space_id"],
            definition_fingerprint=declaration["definition_fingerprint"],
        )
        owners = (
            esp.OwnerDeclaration(
                target.chunk_id, setup_["journal_root"], pw["plan2"].plan_bytes, pw["builder80"]
            ),
        )
        kwargs = dict(
            owners=owners,
            grants=v2.GRANTS_OK,
            restrictions=None,
            template_id=v2.TEMPLATE_ID,
            policy=v2.POLICY,
            runtime=RUNTIME,
            policy_observation=lambda: v2.POLICY,
        )
        view = tmp_path / "enriched-publication"
        view.mkdir(mode=0o700)
        reached = _forbidden_session(monkeypatch)
        result_c = construction.build_publish_enriched_data(
            j["store"],
            store,
            str(view),
            declaration_bytes,
            ((bundle_id, batch_id),),
            (bundle_id,),
            context,
            (),
            deadline_ms=30000,
            **kwargs,
        )
        # The independently assembled staged candidate: the exact
        # final core and identity the composed entry must produce,
        # with the staged candidate identity bound to its distinct
        # final core.
        rowmap = row_builder._build_enriched(
            j["store"],
            store,
            declaration_bytes,
            ((bundle_id, batch_id),),
            deadline_ms=30000,
        )
        staged = file_builder.build_enriched(
            j["store"],
            store,
            rowmap.map_bytes,
            (bundle_id,),
            (),
            context,
            deadline_ms=30000,
            **kwargs,
        )
        final_core = final_core_of(staged.core_bytes)
        final_id = "sha256:" + hashlib.sha256(final_core).hexdigest()
        assert final_id != staged.candidate_id
        assert result_c.snapshot_id == final_id
        assert (result_c.row_count, result_c.partition_count, result_c.source_count) == (1, 1, 1)
        assert (result_c.execution_origin, result_c.qualification, result_c.state) == (
            "VERIFIED_EXISTING_COMPLETE",
            "NOT_QUALIFIED",
            "PUBLISHED_DATA",
        )
        with pytest.raises(FrozenInstanceError):
            result_c.row_count = 2
        print("snapshot_id=" + result_c.snapshot_id, flush=True)
        print("core_sha256=" + hashlib.sha256(final_core).hexdigest(), flush=True)
        # The staged and final manifests share every file, partition,
        # revision and withdrawn field; only the snapshot identity and
        # the validation field differ, each derived from its exact
        # bytes.
        staged_manifest = manifest._parse_enriched(staged.core_bytes)
        final_manifest = manifest._parse_enriched(final_core)
        assert staged_manifest.snapshot_id == staged.candidate_id
        assert final_manifest.snapshot_id == final_id
        assert (
            final_manifest.files,
            final_manifest.partitions,
            final_manifest.active_revisions,
            final_manifest.withdrawn_revisions,
        ) == (
            staged_manifest.files,
            staged_manifest.partitions,
            staged_manifest.active_revisions,
            staged_manifest.withdrawn_revisions,
        )
        # The emitted revision, partition and validation identities in
        # the exact validated final core.
        core_obj = json.loads(final_core)
        assert core_obj["sources"]["active_revisions"] == [j["rev_a"].revision_id]
        assert core_obj["row_count"] == 1
        wire = rrs._parse_enriched(rowmap.map_bytes).rows[0]
        subset = rrs._enriched_subset(rowmap.map_bytes, wire.partition_id)
        assert core_obj["partitions"] == [
            dict(
                partition_id=wire.partition_id,
                row_count=1,
                row_map_sha256=subset.subset_sha256,
                dense_path="z/0dense",
                lexical_path="z/0terms",
            )
        ]
        assert core_obj["validation"] == {
            "state": "passed",
            "validator_fingerprint": publication.ENRICHED_VERIFICATION_FINGERPRINT,
        }
        # The exact validated final directory on disk with the
        # immutable modes and the staged payloads.
        target_dir = view / "snapshots" / final_id[7:]
        assert target_dir.stat().st_mode & 0o777 == 0o500
        assert (target_dir / ".core.json").read_bytes() == final_core
        assert (target_dir / ".core.json").stat().st_mode & 0o777 == 0o400
        for path, blob in staged.files:
            assert (target_dir / path).read_bytes() == blob
            assert (target_dir / path).stat().st_mode & 0o777 == 0o400
        # The fresh original-backed membership: the explicit original
        # with its single row, and the owner reference of the actual
        # selected replacement owner.
        members = json.loads((target_dir / "members").read_bytes())
        assert members["kind"] == "slaif-enriched-source-membership-v1"
        assert members["row_count"] == 1
        assert {e["bundle_container_id"] for e in members["entries"]} == {bundle_id}
        (entry,) = members["entries"]
        assert entry["revision_id"] == j["rev_a"].revision_id
        assert entry["ordinals"] == [0]
        (ref,) = members["owner_references"]
        assert ref == dict(
            ordinal=0,
            job_id=jobs.make_spec(pw["plan2"].plan_bytes).job_id,
            plan_sha256=hashlib.sha256(pw["plan2"].plan_bytes).hexdigest(),
            member_sha256=hashlib.sha256(pw["repl_bytes"]).hexdigest(),
        )
        # The returned final snapshot identity is the one the fixed
        # enriched directory reader freshly reopens, matching the
        # independently validated staged candidate.
        expected = files.validate_enriched_files(
            j["store"], store, staged.core_bytes, staged.files, **kwargs
        )
        assert expected.snapshot_id == staged.candidate_id
        reopened = reader.load_enriched_directory(j["store"], store, str(view), final_id, **kwargs)
        assert reopened.snapshot_id == final_id
        assert reopened.core_bytes == final_core
        assert (
            reopened.row_map,
            reopened.membership,
            reopened.partitions,
        ) == (
            expected.row_map,
            expected.membership,
            expected.partitions,
        )
        # The row correspondence: the selected original revision and
        # exact original scope, the stored batch position, and the
        # independently recomputed representation identity.
        (row,) = reopened.row_map.rows
        expected_row = _expected_row(
            j,
            target,
            j["registry"].bind_chunk(target),
            hashlib.sha256(pw["repl_bytes"]).hexdigest(),
            pw["rendered_repl"],
            pw["direct_repl"].count,
            rr.EnrichedPolicy(),
        )
        assert (
            row.chunk_id,
            row.revision_id,
            row.extraction_id,
            row.bundle_container_id,
            row.batch_container_id,
            row.batch_row,
            row.ordinal,
            row.partition_row,
        ) == (
            target.chunk_id,
            j["rev_a"].revision_id,
            j["extraction_id"],
            bundle_id,
            batch_id,
            0,
            0,
            0,
        )
        assert (
            row.representation_id,
            row.rendered_sha256,
            row.source_scope_sha256,
            row.input_sha256,
            row.token_count,
        ) == (
            expected_row["representation_id"],
            expected_row["rendered_sha256"],
            expected_row["source_scope_sha256"],
            expected_row["input_sha256"],
            expected_row["token_count"],
        )
        # The independent vector identity from the same exact rendered
        # replacement bytes, through the published dense projection.
        (partition,) = reopened.partitions
        decoded = vector_codec.decode(
            partition.dense.container_bytes, partition.dense.container_sha256, bs.POLICY
        )
        assert decoded.shape == (1, 1024)
        assert decoded.matrix.tobytes(order="C") == _expected_matrix(j, [pw["rendered_repl"]])
        assert partition.dense.space_id == declaration["space_id"]
        assert partition.dense.definition_fingerprint == declaration["definition_fingerprint"]
        # The independent lexical terms from the same exact rendered
        # replacement bytes, over the published lexical projection.
        record = rsl._record(partition.lexical_bytes, rsl._ENRICHED_KIND)
        assert record.row_map_sha256 == partition.row_map_sha256
        (declared,) = record.rows
        assert (
            declared.ordinal,
            declared.partition_row,
            declared.chunk_id,
            declared.representation_id,
            declared.rendered_sha256,
        ) == (
            row.ordinal,
            row.partition_row,
            row.chunk_id,
            row.representation_id,
            row.rendered_sha256,
        )
        (bound,) = partition.bound_rows
        assert bound.rendered_text == pw["rendered_repl"]
        assert (
            declared.rendered_sha256
            == hashlib.sha256(pw["rendered_repl"].encode("utf-8")).hexdigest()
        )
        term_policy = technical_analyzer.Policy()
        assert [(t.text, t.start, t.end, t.derivation) for t in declared.terms] == [
            (t.text, t.start, t.end, t.derivation)
            for t in technical_analyzer.analyze(bound.rendered_text, term_policy).terms
        ]
        assert declared.terms
        # The live verified owner observation matches the actual
        # selected replacement owner.
        (evidence,) = partition.owner_evidence
        assert evidence.job_id == jobs.make_spec(pw["plan2"].plan_bytes).job_id
        assert evidence.plan_sha256 == hashlib.sha256(pw["plan2"].plan_bytes).hexdigest()
        assert evidence.accepted_member_sha256 == hashlib.sha256(pw["repl_bytes"]).hexdigest()
        # Byte-stable reuse of the exact final directory: no new
        # publication, no namespace mutation, the durable accepted
        # evidence unaltered.
        before = target_dir.stat()
        second = construction.build_publish_enriched_data(
            j["store"],
            store,
            str(view),
            declaration_bytes,
            ((bundle_id, batch_id),),
            (bundle_id,),
            context,
            (),
            deadline_ms=30000,
            **kwargs,
        )
        assert second == result_c
        assert stable_stat(target_dir) == stable_stat(before)
        assert _durable_evidence(
            setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
        ) == (pw["before_envelope"], pw["before_output"], pw["before_bytes"])
        assert _durable_evidence(
            setup_["journal_root"], pw["plan2"].plan_bytes, setup_["store_root"]
        ) == (pw["repl_envelope"], pw["repl_output"], pw["repl_bytes"])
        v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])
        assert _journal_dirs(setup_["journal_root"]) == sorted(
            [
                jobs.make_spec(setup_["plan1"].plan_bytes).job_id[7:],
                jobs.make_spec(pw["plan2"].plan_bytes).job_id[7:],
            ]
        )
        assert not reached
    finally:
        _release(pw)


def test_stale_owner_refuses_the_joined_publication_before_namespace(
    world, tmp_path, server, monkeypatch
):
    """A stale current policy observation on the joined publication
    path refuses on the fixed existing-COMPLETE owner route before any
    selection or snapshot namespace change, with no tokenizer start
    and unaltered durable accepted evidence."""
    j, setup, inputs, reservation = world
    pw = _produce_default(
        j, setup, inputs, reservation, tmp_path, server, monkeypatch, "m_ppw_stale", "ppw-stale"
    )
    try:
        target = pw["target"]
        setup_ = pw["setup_"]
        store = pw["store"]
        batch_id = pw["batch_id"]
        result = pw["result"]
        assert result.batch.matrix.tobytes(order="C") == _expected_matrix(j, [pw["rendered_repl"]])
        assert json.loads(result.metadata)["dependencies"][
            "representation_policy_fingerprint"
        ] == ebp._enriched_policy_fingerprint(rr.EnrichedPolicy(), rr.BatchPolicy())
        bundle_id = ingestion_store.publish(j["store"], store, j["metadata"], j["members"])
        dependencies = json.loads(result.metadata)["dependencies"]
        declaration = dict(
            schema=1,
            kind="slaif-enriched-row-map-build-declaration-v1",
            space_id=dependencies["space_id"],
            definition_fingerprint="sha256:" + dependencies["definition_fingerprint"],
            representation_policy_fingerprint=dependencies["representation_policy_fingerprint"],
            chunk_policy_fingerprint=target.policy_id.removeprefix("sha256:"),
            normalization_policy_id=dependencies["normalization_policy_id"],
        )
        declaration_bytes = enc(declaration)
        context = econtext(
            space_id=declaration["space_id"],
            definition_fingerprint=declaration["definition_fingerprint"],
        )
        owners = (
            esp.OwnerDeclaration(
                target.chunk_id, setup_["journal_root"], pw["plan2"].plan_bytes, pw["builder80"]
            ),
        )
        view = tmp_path / "enriched-publication"
        view.mkdir(mode=0o700)
        reached = _forbidden_session(monkeypatch)
        with pytest.raises(construction.ConstructionError) as exc:
            construction.build_publish_enriched_data(
                j["store"],
                store,
                str(view),
                declaration_bytes,
                ((bundle_id, batch_id),),
                (bundle_id,),
                context,
                (),
                owners=owners,
                grants=v2.GRANTS_OK,
                restrictions=None,
                template_id=v2.TEMPLATE_ID,
                policy=v2.POLICY,
                runtime=RUNTIME,
                policy_observation=lambda: v2.POLICY_OTHER,
                deadline_ms=30000,
            )
        assert type(exc.value) is construction.EnrichedConstructionError
        assert exc.value.stage == "files"
        assert exc.value.candidate_snapshot_id is None
        assert not exc.value.publication_attempted
        assert not exc.value.selection_attempted
        assert not exc.value.publication_may_exist
        assert not list(view.iterdir())
        assert not reached
        # No new annotation transport and the durable accepted
        # evidence unaltered: both journals verified COMPLETE with
        # their exact saved outputs and member bytes, the original
        # raw available.
        assert setup_["srv"].count("/v1/responses") == 2
        assert _durable_evidence(
            setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
        ) == (pw["before_envelope"], pw["before_output"], pw["before_bytes"])
        assert _durable_evidence(
            setup_["journal_root"], pw["plan2"].plan_bytes, setup_["store_root"]
        ) == (pw["repl_envelope"], pw["repl_output"], pw["repl_bytes"])
        v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])
        assert _journal_dirs(setup_["journal_root"]) == sorted(
            [
                jobs.make_spec(setup_["plan1"].plan_bytes).job_id[7:],
                jobs.make_spec(pw["plan2"].plan_bytes).job_id[7:],
            ]
        )
    finally:
        _release(pw)
