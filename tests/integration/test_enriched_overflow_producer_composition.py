"""Bounded overflow recovery carried through the normal enriched GPU
producer (PAR-011-ENRICHED-OVERFLOW-PRODUCER-A).

ONE actual owned world composes the qualified replacement owner with the
normal bounded enriched batch producer:

- the fixed private preparation (the new private seam
  ``gpu_embedding_producer._produce_enriched_overflow``) runs the
  existing bounded source preflight and the original-backed
  bundle/ordered chunk binding before any annotation work, resolves each
  selected owner through the actual bounded recovery route at most once
  per individual chunk, and hands the exact selected requests to the
  normal fixed producer, whose existing independent owner/plan rebuilds
  and current-policy checks apply at every established boundary,
  including reuse;
- the controlled synthetic native worker witness publishes an actual
  durable enriched batch from one over-budget original annotation that
  selects a fitted replacement (the fixed bounded rule's one halved
  cap): the exact row's counted representation and annotation identity
  are independently recomputed from the selected accepted replacement,
  the original source bytes, original accepted member and original
  durable evidence remain intact, the selected replacement journal is a
  verified COMPLETE with its own published member, and the same composed
  input reuses the verified batch without another annotation call or
  worker start;
- a refused replacement (a needs_review constrained generation) returns
  the recorded original typed over-budget refusal with no batch, no GPU
  parent and the original evidence intact, and an invalid embedding
  journal root is refused at the seam by the existing root admission
  before any preparation or annotation attempt;
- a stale current-policy observation at the producer's own current-owner
  route (after the recovery route's fresh dispatch epochs) refuses with
  the established content-free boundary and no batch, the replacement
  having been durably accepted by the recovery route.

The genuine v3 section-bound accepted plan through the same decision is
named for a separate follow-up instead of widening this order: the
admitted section fixture target is a manually constructed chunk under
the fixture policy (manual_chunk, "owned-section-request-policy"), while
this composition's trusted original-backed bundle binding admits only
the actual native chunking pipeline's chunks, so a section target cannot
be established through the existing bounded source preflight and
original-backed binding without a new bundle seam.  The frozen recovery
lane likewise defers section-specific evidence as dependent work.

All synthetic and offline: owned 127.0.0.1 loopback with a controlled
generator response, the approved cached native tokenizer fixture, and
the repository's controlled synthetic GPU-worker fixture (the only
substitution is the staged /worker.py of the GPU parent launch).  No
installed GPU, no real inference, no deployed gateway, no representative
data or release.  DHA NONE.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess

import pytest

import test_contextualization_owned_reuse as v2
from test_enriched_gpu_embedding_producer_composition import (
    _LAUNCH_KEYS,
    _expected_matrix,
    _harness,
    _worker_args,
)
from test_enriched_replacement_owner_handoff_composition import (
    BUDGET,
    ORIGINAL_CAP,
    REPLACEMENT_CAP,
    RUNTIME,
    _durable_evidence,
    _expected_row,
    _journal_dirs,
    _original_owned,
    _plan_args,
    _read_envelope,
    _rendered,
    _replacement_plans,
    _wire_bodies,
    journey,  # noqa: F401
)
from test_gpu_worker_launch import _prepared_fixture
from test_native_tokenizers import make_native

from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import embedding_job_journal
from slaif_raggedized_helper import (
    enriched_embedding_batch_plan as ebp,
)
from slaif_raggedized_helper import (
    gpu_embedding_producer as producer,
)
from slaif_raggedized_helper import gpu_embedding_worker as parent
from slaif_raggedized_helper import gpu_worker_launch as launch
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import native_tokenizers as nt
from slaif_raggedized_helper import retrieval_representation as rr


@pytest.fixture
def world(journey, tmp_path, monkeypatch):  # noqa: F811
    """The owned over-budget world plus the fixed launch inputs."""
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


def _req(j, setup, *, observation=None):
    """One exact existing OwnerRequest over the setup's original owner."""
    return ebp.OwnerRequest(
        setup["journal_root"],
        setup["plan1"].plan_bytes,
        setup["builder"],
        original=j["rev_a"],
        registry=j["registry"],
        approved_blocks=j["blocks"],
        target=setup["target"],
        grants=v2.GRANTS_OK,
        restrictions=None,
        template_id=v2.TEMPLATE_ID,
        policy=v2.POLICY,
        runtime=RUNTIME,
        policy_observation=observation,
        store=derived_store.Store(setup["store_root"]),
    )


def test_overflow_producer_replacement_batch_and_reuse(world, tmp_path, server, monkeypatch):
    """The actual durable enriched batch from one over-budget original
    annotation that selects a fitted replacement: independent
    recomputation of the exact row from the selected accepted
    replacement, the original evidence intact, the replacement journal
    COMPLETE, and reuse of the same composed input without another
    annotation call or worker start."""
    j, setup, inputs, reservation = world
    intercept, starts, descriptors = _harness(tmp_path)
    setup_ = _original_owned(j, tmp_path, server, "m_op_main", name="op-main")
    target = setup_["target"]
    title = j["rev_a"].source.title
    rendered_orig = _rendered(title, target.heading_path, setup_["long_ctx"], target.text)
    rendered_repl = _rendered(title, target.heading_path, setup_["short_ctx"], target.text)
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
        assert direct_orig.count > BUDGET.max_tokens >= direct_repl.count
        assert direct_repl.count == nt.count(j["t"], j["runtime"], rendered_repl).count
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

        result = None
        with derived_store.Store(tmp_path) as store:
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
                    enriched_policy=BUDGET,
                )
            assert starts == [1]
            assert not result.reused and len(result.batch.row_ids) == 1
            assert boundaries == [
                "before_model",
                "before_encode",
                "before_publish",
                "before_complete",
            ]
            # The one over-budget original and its one fitted
            # replacement: two annotation calls in total, the fixed
            # bounded rule halving the admitted cap, the configured
            # identity preserved.
            assert setup_["srv"].count("/v1/responses") == 2
            bodies = _wire_bodies(setup_)
            assert [body["max_output_tokens"] for body in bodies] == [
                ORIGINAL_CAP,
                REPLACEMENT_CAP,
            ]
            for field in ("model", "input", "instructions", "temperature", "top_p", "text"):
                assert bodies[0][field] == bodies[1][field]
            # The bounded current-policy observation was fresh and
            # matching at the recovery dispatch epochs and at every
            # producer boundary.
            assert observations and all(observed == v2.POLICY for observed in observations)
            durable = json.loads(result.metadata)
            rows = durable["rows"]
            assert len(rows) == 1
            # Independently recompute the exact row's counted
            # representation and annotation identity from the selected
            # accepted replacement (the independently read durable
            # member digest as annotation provenance).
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
                BUDGET,
            )
            # The actual encoder request receipts are bound to the
            # durable vector payload of the replacement text.
            expected = _expected_matrix(j, [rendered_repl])
            assert result.batch.matrix.tobytes(order="C") == expected
            assert durable["vector_payload_sha256"] == hashlib.sha256(expected).hexdigest()
            # Verified completion through the actual durable typed
            # journal and output reader.
            states = []
            with embedding_job_journal.Journal(tmp_path).own(plan_bytes[0]) as handle:
                states = [entry["state"]["status"] for entry in handle.read()[0]["events"]]
                assert states == ["PENDING", "CLAIMED", "RUNNING", "COMPLETE"]
                assert handle.verified_output(store, result.metadata).ref == result.output_ref
            # The successful replacement leaves the original accepted
            # evidence intact: the original envelope, accepted output
            # and member bytes are the exact saved values, and the
            # original extraction and source bytes read back intact.
            after_envelope, after_output, after_bytes = _durable_evidence(
                setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
            )
            assert (after_envelope, after_output, after_bytes) == (
                before_envelope,
                before_output,
                before_bytes,
            )
            v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])
            assert not list(Path(setup["staging_root"]).iterdir())
            reservation.assert_owned()
            print("job_id=" + result.job_id, flush=True)
            print("output_ref=" + result.output_ref, flush=True)
            print("metadata_sha256=" + hashlib.sha256(result.metadata).hexdigest(), flush=True)
            print(
                "execution_record_sha256=" + hashlib.sha256(result.execution_record).hexdigest(),
                flush=True,
            )
            print(
                "native_record_sha256=" + hashlib.sha256(result.native_runtime_record).hexdigest(),
                flush=True,
            )
            print("journal_trace=" + ",".join(states), flush=True)
        # Reuse: the same composed input, the verified batch, no new
        # annotation call or worker start.  The replacement is already
        # COMPLETE, so the recovery route reopens it without dispatch
        # and the producer reuses through its own boundary.

        def no_parent(*_args, **_kwargs):
            raise AssertionError("reuse must not start a GPU parent")

        boundaries.clear()
        plan_bytes.clear()
        req2 = _req(j, setup_, observation=observe)
        try:
            with derived_store.Store(tmp_path) as store:
                with monkeypatch.context() as context:
                    context.setattr(parent.GPUEmbeddingWorker, "__init__", no_parent)
                    result2 = producer._produce_enriched_overflow(
                        *args,
                        inputs,
                        reservation,
                        store,
                        tmp_path,
                        trusted_test_authorization,
                        requests=(req2,),
                        generator=setup_["generator"],
                        enriched_policy=BUDGET,
                    )
            assert result2.reused
            assert result2.job_id == result.job_id
            assert result2.output_ref == result.output_ref
            assert result2.metadata == result.metadata
            assert boundaries == ["before_model", "before_reuse"]
            assert setup_["srv"].count("/v1/responses") == 2
            assert starts == [1]
            # The reuse leaves the original accepted evidence intact as
            # well: the exact saved envelope, accepted output and member
            # bytes, and the original extraction and source bytes.
            reuse_envelope, reuse_output, reuse_bytes = _durable_evidence(
                setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
            )
            assert (reuse_envelope, reuse_output, reuse_bytes) == (
                before_envelope,
                before_output,
                before_bytes,
            )
            v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])
            reservation.assert_owned()
        finally:
            req2.store.close()
    finally:
        req.store.close()
        for fd in descriptors:
            os.close(fd)


def test_overflow_producer_composed_refusals(world, tmp_path, server, monkeypatch):
    """The composed refusal witness: a refused replacement returns the
    recorded original typed over-budget refusal with no batch, and an
    invalid embedding journal root is refused at the seam by the
    existing root admission before any preparation or annotation
    attempt."""
    j, setup, inputs, reservation = world
    intercept, starts, descriptors = _harness(tmp_path)
    setup_ = _original_owned(
        j, tmp_path, server, "m_op_rej", name="op-rej", needs_review_caps={REPLACEMENT_CAP}
    )
    target = setup_["target"]
    rendered_orig = _rendered(
        j["rev_a"].source.title, target.heading_path, setup_["long_ctx"], target.text
    )
    try:
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        direct_orig = nt.count(definition, runtime, rendered_orig)
        assert direct_orig.count > BUDGET.max_tokens
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
        )
        _builder80, _built2, plan2 = _replacement_plans(setup_)
        req = _req(j, setup_)
        args = _worker_args(_plan_args(j, [target.chunk_id]))

        def allow(_data, _boundary):
            return "a" * 64

        try:
            with derived_store.Store(tmp_path) as store:
                with monkeypatch.context() as context:
                    context.setattr(subprocess.Popen, "__init__", intercept)
                    with pytest.raises(
                        rr._EnrichedTokenOverflowError,
                        match="^enriched representation refused$",
                    ) as caught:
                        producer._produce_enriched_overflow(
                            *args,
                            inputs,
                            reservation,
                            store,
                            tmp_path,
                            allow,
                            requests=(req,),
                            generator=setup_["generator"],
                            enriched_policy=BUDGET,
                        )
        finally:
            req.store.close()
        # The recorded original typed refusal with its bounded
        # evidence: the original owner's actual over-budget count and
        # accepted-member digest.
        assert (caught.value.evidence.count, caught.value.evidence.limit) == (
            direct_orig.count,
            BUDGET.max_tokens,
        )
        assert caught.value.evidence.annotation_digest == hashlib.sha256(before_bytes).hexdigest()
        assert caught.value.evidence.revision_id == j["rev_a"].revision_id
        assert caught.value.evidence.chunk_id == target.chunk_id
        # The refused replacement state stays unchanged: a terminal
        # REJECTED with no output, the original durable evidence
        # intact, no batch and no GPU parent.
        envelope = _read_envelope(setup_["journal_root"], plan2.plan_bytes)
        assert envelope["events"][-1]["state"]["status"] == "REJECTED"
        assert envelope["outputs"] == []
        assert setup_["srv"].count("/v1/responses") == 2
        assert starts == []
        objects = tmp_path / "derived" / "v1" / "objects"
        assert not (objects.exists() and any(objects.iterdir()))
        assert not list(Path(setup["staging_root"]).iterdir())
        after_envelope, after_output, after_bytes = _durable_evidence(
            setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
        )
        assert (after_envelope, after_output, after_bytes) == (
            before_envelope,
            before_output,
            before_bytes,
        )
        v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])
        reservation.assert_owned()

        # The invalid embedding journal root is refused at the seam by
        # the existing root admission: no preparation and no annotation
        # attempt, with the same content-free boundary as the frozen
        # enriched producer.
        prepares = []
        original_prepare = launch.prepare

        def count_prepare(**kwargs):
            prepares.append(1)
            return original_prepare(**kwargs)

        req = _req(j, setup_)
        try:
            with derived_store.Store(tmp_path) as store:
                with monkeypatch.context() as context:
                    context.setattr(subprocess.Popen, "__init__", intercept)
                    context.setattr(launch, "prepare", count_prepare)
                    for journal_root in ("/", 123):
                        with pytest.raises(producer.ProducerRefused) as refused:
                            producer._produce_enriched_overflow(
                                *args,
                                inputs,
                                reservation,
                                store,
                                journal_root,
                                allow,
                                requests=(req,),
                                generator=setup_["generator"],
                                enriched_policy=BUDGET,
                            )
                        assert str(refused.value) == "GPU producer refused"
                        assert refused.value.args == ("GPU producer refused",)
                        assert refused.value.owner is None
        finally:
            req.store.close()
        assert prepares == []
        assert starts == []
        assert setup_["srv"].count("/v1/responses") == 2
        assert _journal_dirs(setup_["journal_root"]) == sorted(
            [
                jobs.make_spec(setup_["plan1"].plan_bytes).job_id[7:],
                jobs.make_spec(plan2.plan_bytes).job_id[7:],
            ]
        )
        assert not list(Path(setup["staging_root"]).iterdir())
        reservation.assert_owned()
    finally:
        for fd in descriptors:
            os.close(fd)


def test_overflow_producer_stale_policy_at_boundary_returns_no_batch(
    world, tmp_path, server, monkeypatch
):
    """A stale current-policy observation at the producer's own
    current-owner route (after the recovery route's fresh dispatch
    epochs) refuses with the established content-free boundary and no
    batch, the replacement having been durably accepted by the
    recovery route."""
    j, setup, inputs, reservation = world
    intercept, starts, descriptors = _harness(tmp_path)
    setup_ = _original_owned(j, tmp_path, server, "m_op_stale", name="op-stale")
    target = setup_["target"]
    try:
        _builder80, _built2, plan2 = _replacement_plans(setup_)
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
        )
        # The recovery route's established observation epochs: the
        # original COMPLETE reopen, the one fresh dispatch's bounded
        # pre-dispatch and pre-publish observations, and the
        # replacement's COMPLETE-only counted gate.  The current
        # policy changes only after those, so the producer's own
        # current-owner route observes a stale one.
        observed = []

        def observe():
            value = v2.POLICY if len(observed) < 4 else v2.POLICY_OTHER
            observed.append(value)
            return value

        req = _req(j, setup_, observation=observe)
        args = _worker_args(_plan_args(j, [target.chunk_id]))
        boundaries, plan_bytes = [], []

        def trusted_test_authorization(data, boundary):
            assert type(data) is bytes
            boundaries.append(boundary)
            plan_bytes.append(data)
            return "a" * 64

        try:
            with derived_store.Store(tmp_path) as store:
                with monkeypatch.context() as context:
                    context.setattr(subprocess.Popen, "__init__", intercept)
                    with pytest.raises(producer.ProducerRefused) as refused:
                        producer._produce_enriched_overflow(
                            *args,
                            inputs,
                            reservation,
                            store,
                            tmp_path,
                            trusted_test_authorization,
                            requests=(req,),
                            generator=setup_["generator"],
                            enriched_policy=BUDGET,
                        )
        finally:
            req.store.close()
        assert str(refused.value) == "GPU producer refused"
        assert refused.value.owner is None
        # The recovery route saw fresh matching observations at its
        # dispatch epochs; the producer's first boundary saw the stale
        # current policy and refused before any tokenizer invocation or
        # transport.
        assert observed[:4] == [v2.POLICY] * 4
        assert observed[4] == v2.POLICY_OTHER
        assert len(observed) == 5
        # The replacement was durably accepted by the recovery route's
        # bounded publish closure, but no batch exists.
        repl_envelope, _repl_output, _repl_bytes = _durable_evidence(
            setup_["journal_root"], plan2.plan_bytes, setup_["store_root"]
        )
        assert repl_envelope["events"][-1]["state"]["status"] == "COMPLETE"
        assert setup_["srv"].count("/v1/responses") == 2
        assert starts == []
        assert boundaries == []
        objects = tmp_path / "derived" / "v1" / "objects"
        assert not (objects.exists() and any(objects.iterdir()))
        assert not list(Path(setup["staging_root"]).iterdir())
        after_envelope, after_output, after_bytes = _durable_evidence(
            setup_["journal_root"], setup_["plan1"].plan_bytes, setup_["store_root"]
        )
        assert (after_envelope, after_output, after_bytes) == (
            before_envelope,
            before_output,
            before_bytes,
        )
        v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])
        reservation.assert_owned()
    finally:
        for fd in descriptors:
            os.close(fd)
