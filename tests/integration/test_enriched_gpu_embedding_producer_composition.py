"""Actual owned enriched GPU producer over the shared raw lifecycle
(PAR-011-OWNED-ENRICHED-GPU-PRODUCER-A).

ONE actual owned world drives the private enriched producer entry through
the repository's controlled synthetic GPU-worker fixture:

- the exact bounded owner requests are real completed and published owned
  annotations (127.0.0.1 loopback, cached synthetic native fixture); the
  plan is the actual fixed gpu_embedding_plan._build_enriched with its
  source preflight, rebuilt at every authorization boundary under the same
  owner and actual intended launch;
- the only substitution is the staged /worker.py of the GPU parent launch
  (argv[0] == /usr/bin/prlimit), swapped for the identical staged script
  with the controlled synthetic backend injected at the recorded boundary;
  the isolated tokenizer count workers never match, and the normal
  preparation, dispatch, durable typed journal, publication, receipt,
  reuse and cleanup paths are all actual;
- the counted enriched texts and actual encoder request receipts are
  bound to the durable batch (exact admitted row identities, rendered and
  input hashes, fenced token counts, exact normalized vector payload
  bytes), completion is verified through the actual journal output
  reader, and reuse re-enters the same owner with no new GPU parent;
- the explicit first idle binds the observed execution record and durable
  completion. The changed-policy test sees the original approval decline
  a different plan before model work;
- a fixed bounded negative on the actual enrolled owner refuses an
  authorization epoch change at before_encode with state inspection at
  the exact authorization and journal boundary;
- an invalid journal root (the root path, or a non-path value) refuses
  with the content-free ProducerRefused before any preparation on both
  the public raw and the private enriched entries.

All synthetic and offline: no installed GPU, no real inference, no corpus
loop, no snapshot publication, no CLI wiring, no persistent authority
carrier, no change to installed hardware.  DHA NONE.
"""

import hashlib
import json
import math
import os
import re
import struct
from contextlib import ExitStack
from dataclasses import asdict, replace
from pathlib import Path
import subprocess

import pytest

from test_gpu_worker_launch import _prepared_fixture
from test_embedding_batch_plan_composition import journey as raw_journey  # noqa: F401
from test_embedding_artifacts import write_config
from test_owned_enriched_embedding_batch_plan_composition import (
    _complete,
    _plan_args,
    _rendered,
    _request,
    journey,  # noqa: F401
)
from slaif_raggedized_helper import context_artifacts as ca
from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import embedding_artifacts
from slaif_raggedized_helper import embedding_job_journal
from slaif_raggedized_helper import embedding_tokenizer
from slaif_raggedized_helper import gpu_embedding_producer as producer
from slaif_raggedized_helper import gpu_embedding_worker as parent
from slaif_raggedized_helper import gpu_worker_launch as launch
from slaif_raggedized_helper import gpu_worker_protocol as wire
from slaif_raggedized_helper import native_tokenizers as nt
from slaif_raggedized_helper import retrieval_representation as rr

_LAUNCH_KEYS = (
    "source_root",
    "staging_root",
    "runtime_root",
    "packages_root",
    "lease_root",
    "device",
    "drivers",
    "resource",
    "wire_policy",
)


@pytest.fixture
def owned(journey, tmp_path, monkeypatch):  # noqa: F811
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


def _worker_args(args):
    """The exact model-artifact preparation the controlled worker
    requires: the deterministic synthetic weights under the exact
    safetensors name and the controlled vocabulary config."""
    args = list(args)
    manifest = json.loads(args[4])
    weight = next(item for item in manifest["files"] if item["role"] == "weights")
    root = Path(args[5])
    (root / weight["path"]).rename(root / "model.safetensors")
    weight["path"] = "model.safetensors"
    write_config(
        root,
        manifest,
        "config",
        {"model_type": "xlm-roberta", "hidden_size": 1024, "vocab_size": 20, "pad_token_id": 1},
    )
    args[4] = json.dumps(manifest).encode()
    args[8] = embedding_artifacts.verify_artifacts(args[4], args[5]).inventory_id
    return args


def _harness(tmp_path):
    """The recorded substitution boundary: only the staged /worker.py of
    the GPU parent launch is swapped, for the identical staged script with
    the controlled synthetic backend injected; the isolated tokenizer
    count workers never match and keep their actual execution."""
    starts, descriptors = [], []
    original = subprocess.Popen.__init__

    def intercept(process, argv, **kwargs):
        argv = list(argv)
        if argv[0] == "/usr/bin/prlimit" and "/worker.py" in argv:
            starts.append(1)
            index = argv.index("/worker.py")
            old_fd = int(argv[index - 1].rsplit("/", 1)[-1])
            script = Path(f"/proc/self/fd/{old_fd}").read_text()
            marker = 'if __name__ == "__main__":\n    sys.exit(main())'
            injection = """
class FakeBackend:
    def __init__(self, manifest, root, definition, tokenizer, inventory, lease, uuid):
        self.space = embedding_space.admit(manifest, root, definition, tokenizer, inventory)
        self._vocab = 20
    def forward_cls(self, rows):
        return [[float(row[0]), float(len(row))] + [0.0] * 1022 for row in rows]
    def close(self):
        pass
gpu_embedding_backend.GPUEmbeddingBackend = FakeBackend
"""
            assert script.count(marker) == 1
            harness = script.replace(marker, injection + "\n" + marker).encode()
            print("producer_harness_sha256=" + hashlib.sha256(harness).hexdigest(), flush=True)
            path = tmp_path / "producer-harness.py"
            path.write_bytes(harness)
            path.chmod(0o400)
            fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC)
            descriptors.append(fd)
            argv[index - 1] = f"/proc/self/fd/{fd}"
            kwargs["pass_fds"] = tuple(
                fd if value == old_fd else value for value in kwargs["pass_fds"]
            )
        return original(process, argv, **kwargs)

    return intercept, starts, descriptors


def _text(j, target, handle):
    return _rendered(j["rev_a"].source.title, target.heading_path, handle[5], target.text)


def _expected_matrix(j, texts):
    """The exact normalized payload the controlled backend must produce:
    each row is the L2 normalization of (first token id, token count,
    0 ...) over the actual native tokenization of the exact rendered
    text, through the repository's own tokenizer session."""
    flat = []
    with embedding_tokenizer.TokenIDSession(j["t"], j["runtime"]) as native:
        for text in texts:
            ids = native.encode(text).ids
            first, count = float(ids[0]), float(len(ids))
            magnitude = math.sqrt(first * first + count * count)
            flat += [first / magnitude, count / magnitude] + [0.0] * 1022
    return struct.pack("<%df" % len(flat), *flat)


def test_owned_enriched_gpu_producer_composition(owned, tmp_path, server, monkeypatch):
    """The actual owned synthetic accepted source through the private
    enriched producer: exact substitution boundary, counted enriched
    texts and actual encoder request receipts bound to the durable
    batch, verified completion, and reuse with no new GPU parent."""
    j, setup, inputs, reservation = owned
    intercept, starts, descriptors = _harness(tmp_path)
    t1, t2 = j["targets"]
    h1 = _complete(j, t1, tmp_path, "gpu-produce-1", server)
    h2 = _complete(j, t2, tmp_path, "gpu-produce-2", server)
    assert h1[4].status == "RUNNING" and h2[4].status == "RUNNING"
    args = _worker_args(_plan_args(j, [t1.chunk_id, t2.chunk_id]))
    boundaries, plan_bytes = [], []

    def trusted_test_authorization(data, boundary):
        assert type(data) is bytes
        boundaries.append(boundary)
        plan_bytes.append(data)
        return "a" * 64

    reqs = (_request(j, t1, *h1[:4]), _request(j, t2, *h2[:4]))
    result = None
    try:
        with derived_store.Store(tmp_path) as store:
            with monkeypatch.context() as context:
                context.setattr(subprocess.Popen, "__init__", intercept)
                result = producer._produce_enriched(
                    *args,
                    inputs,
                    reservation,
                    store,
                    tmp_path,
                    trusted_test_authorization,
                    requests=reqs,
                )
            assert starts == [1]
            assert not result.reused and len(result.batch.row_ids) == 2
            assert boundaries == [
                "before_model",
                "before_encode",
                "before_publish",
                "before_complete",
            ]
            durable = json.loads(result.metadata)
            rows = durable["rows"]
            # Counted enriched texts bound to the durable batch rows,
            # each with the exact admitted annotation identity.
            for i, (target, handle) in enumerate(((t1, h1), (t2, h2))):
                outcome = handle[4]
                text = _text(j, target, handle)
                scope = outcome.accepted.enriched_scope
                identity = dict(
                    revision_id=target.revision_id,
                    extraction_id=target.extraction_id,
                    chunk_id=target.chunk_id,
                    source=j["rev_a"].source.model_dump(mode="json"),
                    scope=scope.model_dump(mode="json"),
                    variant="enriched",
                    provenance=rr.ENRICHMENT_PROVENANCE,
                    annotation_digest=hashlib.sha256(
                        ca.encode_accepted(outcome.accepted)
                    ).hexdigest(),
                    policy=asdict(rr.EnrichedPolicy()),
                    rendered_sha256=hashlib.sha256(text.encode()).hexdigest(),
                )
                row = rows[i]
                assert row["rendered_sha256"] == hashlib.sha256(text.encode()).hexdigest()
                assert (
                    row["input_sha256"]
                    == hashlib.sha256(
                        json.dumps([text, None], ensure_ascii=True, separators=(",", ":")).encode()
                    ).hexdigest()
                )
                assert row["token_count"] == nt.count(j["t"], j["runtime"], text).count
                assert (
                    row["representation_id"]
                    == hashlib.sha256(
                        json.dumps(
                            identity, sort_keys=True, ensure_ascii=True, separators=(",", ":")
                        ).encode()
                    ).hexdigest()
                )
            # Actual encoder request receipts bound to the durable
            # vector payload.
            expected = _expected_matrix(j, [_text(j, t1, h1), _text(j, t2, h2)])
            assert result.batch.matrix.tobytes(order="C") == expected
            assert durable["vector_payload_sha256"] == hashlib.sha256(expected).hexdigest()
            # Verified completion through the actual durable typed
            # journal and output reader.
            states = []
            with embedding_job_journal.Journal(tmp_path).own(plan_bytes[0]) as handle:
                states = [entry["state"]["status"] for entry in handle.read()[0]["events"]]
                assert states == ["PENDING", "CLAIMED", "RUNNING", "COMPLETE"]
                assert handle.verified_output(store, result.metadata).ref == result.output_ref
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
        # Reuse: the same owner and the exact stored batch, with no new
        # GPU parent.

        def no_parent(*_args, **_kwargs):
            raise AssertionError("reuse must not start a GPU parent")

        boundaries.clear()
        reqs2 = (_request(j, t1, *h1[:4]), _request(j, t2, *h2[:4]))
        try:
            with derived_store.Store(tmp_path) as store:
                with monkeypatch.context() as context:
                    context.setattr(parent.GPUEmbeddingWorker, "__init__", no_parent)
                    result2 = producer._produce_enriched(
                        *args,
                        inputs,
                        reservation,
                        store,
                        tmp_path,
                        trusted_test_authorization,
                        requests=reqs2,
                    )
            assert result2.reused
            assert result2.job_id == result.job_id
            assert result2.output_ref == result.output_ref
            assert result2.metadata == result.metadata
            assert boundaries == ["before_model", "before_reuse"]
            assert starts == [1]
            reservation.assert_owned()
        finally:
            for request in reqs2:
                request.store.close()
    finally:
        for request in reqs:
            request.store.close()
        for fd in descriptors:
            os.close(fd)


def test_owned_enriched_gpu_producer_explicit_first_idle(owned, tmp_path, server, monkeypatch):
    """The explicit first idle binds observed execution, completion, and approved reuse."""
    j, _setup, inputs, reservation = owned
    target = j["targets"][0]
    annotation = _complete(j, target, tmp_path, "gpu-first-idle", server)
    args = _worker_args(_plan_args(j, [target.chunk_id]))
    intercept, starts, descriptors = _harness(tmp_path)
    policy = replace(inputs.wire_policy, batch_first_idle_seconds_v1=60)
    inputs = replace(inputs, wire_policy=policy)
    changed_inputs = replace(inputs, wire_policy=replace(policy, batch_first_idle_seconds_v1=59))
    approvals, observations = [], []
    observe = producer._observe

    def observe_execution(*args):
        observed = observe(*args)
        observations.append(observed.execution_record)
        return observed

    def authorize(data, boundary):
        assert type(data) is bytes
        approvals.append((boundary, data))
        return "a" * 64 if data == approvals[0][1] else None

    def no_parent(*_args, **_kwargs):
        pytest.fail("the reuse and changed-policy checks must see no new GPU parent")

    try:
        with ExitStack() as cleanup:
            store = cleanup.enter_context(derived_store.Store(tmp_path))
            context = cleanup.enter_context(monkeypatch.context())
            context.setattr(subprocess.Popen, "__init__", intercept)
            context.setattr(producer, "_observe", observe_execution)

            def produce_with(launch_inputs):
                request = _request(j, target, *annotation[:4])
                try:
                    return producer._produce_enriched(
                        *args,
                        launch_inputs,
                        reservation,
                        store,
                        tmp_path,
                        authorize,
                        requests=(request,),
                    )
                finally:
                    request.store.close()

            first = produce_with(inputs)
            assert not first.reused and len(first.batch.row_ids) == 1
            assert starts == [1]
            assert observations == [first.execution_record]
            worker = wire.parse(observations[0])["worker"]["record"]
            assert worker["wire_policy"]["batch_first_idle_seconds_v1"] == 60
            assert worker["wire_policy"] == wire.policy_map(policy)
            assert worker["wire_policy_id"] == wire.policy_id(policy)
            approved = approvals[0][1]
            assert approvals == [
                (boundary, approved)
                for boundary in (
                    "before_model",
                    "before_encode",
                    "before_publish",
                    "before_complete",
                )
            ]
            fingerprint = hashlib.sha256(observations[0]).hexdigest()
            assert json.loads(approved)["dependencies"]["execution_fingerprint"] == fingerprint
            journal = embedding_job_journal.Journal(tmp_path)
            with journal.own(approved) as handle:
                completed = handle.read()
                assert [event["state"]["status"] for event in completed[0]["events"]] == [
                    "PENDING",
                    "CLAIMED",
                    "RUNNING",
                    "COMPLETE",
                ]
                assert handle.verified_output(store, first.metadata).ref == first.output_ref

            context.setattr(parent.GPUEmbeddingWorker, "__init__", no_parent)
            reused = produce_with(inputs)
            assert reused.reused
            assert reused.job_id == first.job_id
            assert reused.output_ref == first.output_ref
            assert reused.metadata == first.metadata
            assert reused.execution_record == first.execution_record
            assert approvals[4:] == [("before_model", approved), ("before_reuse", approved)]
            with journal.own(approved) as handle:
                assert handle.read() == completed

            with pytest.raises(producer.ProducerRefused) as refused:
                produce_with(changed_inputs)
            assert refused.value.owner is None
            [(boundary, changed_plan)] = approvals[6:]
            assert boundary == "before_model"
            assert changed_plan != approved
            assert json.loads(changed_plan)["dependencies"]["execution_fingerprint"] != fingerprint
            assert starts == [1]
            assert observations == [first.execution_record]
            with journal.own(approved) as handle:
                assert handle.read() == completed
                assert handle.verified_output(store, first.metadata).ref == first.output_ref
            reservation.assert_owned()
    finally:
        for fd in descriptors:
            os.close(fd)


def test_owned_enriched_gpu_producer_epoch_change_before_encode(
    owned, tmp_path, server, monkeypatch
):
    """A fixed bounded negative on the actual enrolled owner: an
    authorization epoch change at before_encode retains the existing
    refusal and cleanup, with state inspection at the exact
    authorization and journal boundary."""
    j, setup, inputs, reservation = owned
    intercept, starts, descriptors = _harness(tmp_path)
    t1, t2 = j["targets"]
    h1 = _complete(j, t1, tmp_path, "gpu-refuse-1", server)
    h2 = _complete(j, t2, tmp_path, "gpu-refuse-2", server)
    args = _worker_args(_plan_args(j, [t1.chunk_id, t2.chunk_id]))
    boundaries, plan_bytes = [], []

    def changed_epoch(data, boundary):
        assert type(data) is bytes
        boundaries.append(boundary)
        plan_bytes.append(data)
        return "b" * 64 if boundary == "before_encode" else "a" * 64

    reqs = (_request(j, t1, *h1[:4]), _request(j, t2, *h2[:4]))
    try:
        with derived_store.Store(tmp_path) as store:
            with monkeypatch.context() as context:
                context.setattr(subprocess.Popen, "__init__", intercept)
                with pytest.raises(producer.ProducerRefused) as refused:
                    producer._produce_enriched(
                        *args, inputs, reservation, store, tmp_path, changed_epoch, requests=reqs
                    )
        assert str(refused.value) == "GPU producer refused"
        assert refused.value.owner is None
        assert starts == [1]
        assert boundaries == ["before_model", "before_encode"]
        # State inspection at the exact authorization and journal
        # boundary: the actual enrolled owner fenced the RUNNING event
        # and the dispatch was never attempted.
        with embedding_job_journal.Journal(tmp_path).own(plan_bytes[0]) as handle:
            events = handle.read()[0]["events"]
            assert [entry["state"]["status"] for entry in events] == [
                "PENDING",
                "CLAIMED",
                "RUNNING",
                "FAILED",
            ]
            # The actual enrolled owner fenced the claimed and running
            # events under one identity; the pending and terminal events
            # carry no owner.  (Reopening the journal claims a fresh
            # owner identity, so the bound is the event-recorded one.)
            claimed = next(entry for entry in events if entry["state"]["status"] == "CLAIMED")
            running = next(entry for entry in events if entry["state"]["status"] == "RUNNING")
            assert re.fullmatch(r"[0-9a-f]{32}", claimed["state"]["owner_id"])
            assert running["state"]["owner_id"] == claimed["state"]["owner_id"]
            assert running["state"]["attempt_id"] == claimed["state"]["attempt_id"]
            assert events[0]["state"]["owner_id"] is None
            assert events[-1]["state"]["owner_id"] is None
        # The plan rows carry the actual fenced counts for the exact
        # enriched texts at the refusal boundary.
        for i, (target, handle) in enumerate(((t1, h1), (t2, h2))):
            text = _text(j, target, handle)
            row = json.loads(plan_bytes[0])["rows"][i]
            assert row["rendered_sha256"] == hashlib.sha256(text.encode()).hexdigest()
            assert row["token_count"] == nt.count(j["t"], j["runtime"], text).count
        objects = tmp_path / "derived" / "v1" / "objects"
        assert not (objects.exists() and any(objects.iterdir()))
        reservation.assert_owned()
    finally:
        for request in reqs:
            request.store.close()
        for fd in descriptors:
            os.close(fd)


def test_enriched_entry_invalid_journal_root_refuses_before_preparation(
    owned, tmp_path, server, monkeypatch
):
    """An invalid journal root (the root path, or a non-path value)
    retains the content-free ProducerRefused with no preparation on the
    private enriched entry: the chunk and journal-path preflights stay
    inside the shared caught boundary."""
    j, setup, inputs, reservation = owned
    t1, t2 = j["targets"]
    h1 = _complete(j, t1, tmp_path, "gpu-jroot-1", server)
    h2 = _complete(j, t2, tmp_path, "gpu-jroot-2", server)
    args = _worker_args(_plan_args(j, [t1.chunk_id, t2.chunk_id]))
    prepares = []
    original_prepare = launch.prepare

    def count_prepare(**kwargs):
        prepares.append(1)
        return original_prepare(**kwargs)

    def allow(_data, _boundary):
        return "a" * 64

    reqs = (_request(j, t1, *h1[:4]), _request(j, t2, *h2[:4]))
    try:
        with derived_store.Store(tmp_path) as store:
            with monkeypatch.context() as context:
                context.setattr(launch, "prepare", count_prepare)
                for journal_root in ("/", 123):
                    with pytest.raises(producer.ProducerRefused) as refused:
                        producer._produce_enriched(
                            *args, inputs, reservation, store, journal_root, allow, requests=reqs
                        )
                    assert str(refused.value) == "GPU producer refused"
                    assert refused.value.args == ("GPU producer refused",)
                    assert refused.value.owner is None
        assert prepares == []
        assert not list(Path(setup["staging_root"]).iterdir())
        reservation.assert_owned()
    finally:
        for request in reqs:
            request.store.close()


def test_raw_entry_invalid_journal_root_refuses_before_preparation(
    raw_journey,  # noqa: F811
    tmp_path,
    monkeypatch,
):
    """The public raw entry retains the same content-free,
    pre-preparation refusal for an invalid journal root."""
    raw_args = list(raw_journey[0])
    manifest = json.loads(raw_args[4])
    weight = next(item for item in manifest["files"] if item["role"] == "weights")
    root = Path(raw_args[5])
    (root / weight["path"]).rename(root / "model.safetensors")
    weight["path"] = "model.safetensors"
    write_config(
        root,
        manifest,
        "config",
        {"model_type": "xlm-roberta", "hidden_size": 1024, "vocab_size": 20, "pad_token_id": 1},
    )
    raw_args[4] = json.dumps(manifest).encode()
    raw_args[8] = embedding_artifacts.verify_artifacts(raw_args[4], raw_args[5]).inventory_id
    raw_args[3] = raw_args[3][:1]
    setup, reservation = _prepared_fixture(tmp_path, monkeypatch)
    setup.update(
        artifact_root=str(raw_args[5]),
        manifest=raw_args[4],
        definition=raw_args[6],
        tokenizer=raw_args[7],
        inventory_id=raw_args[8],
    )
    inputs = producer.LaunchInputs(*(setup[key] for key in _LAUNCH_KEYS))
    prepares = []
    original_prepare = launch.prepare

    def count_prepare(**kwargs):
        prepares.append(1)
        return original_prepare(**kwargs)

    def allow(_data, _boundary):
        return "a" * 64

    try:
        with derived_store.Store(tmp_path) as store:
            with monkeypatch.context() as context:
                context.setattr(launch, "prepare", count_prepare)
                for journal_root in ("/", 123):
                    with pytest.raises(producer.ProducerRefused) as refused:
                        producer.produce(*raw_args, inputs, reservation, store, journal_root, allow)
                    assert str(refused.value) == "GPU producer refused"
                    assert refused.value.args == ("GPU producer refused",)
                    assert refused.value.owner is None
        assert prepares == []
        assert not list(Path(setup["staging_root"]).iterdir())
        reservation.assert_owned()
    finally:
        reservation.close()
