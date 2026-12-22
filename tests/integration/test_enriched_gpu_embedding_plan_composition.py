"""Actual owned enriched plan bound to a borrowed, unstarted GPU launch
(PAR-011-ENRICHED-GPU-BOUND-PLAN-A).

ONE actual combined seam over the reviewed actual synthetic owner fixture:
the actual fresh owned source planner revalidated on the validated
original bundle and current owner authority, bound by the established
GPU pipeline (launch reservation, borrowed unstarted launch prediction,
startup and dependency bindings, wire caps, prediction recheck and
canonical plan/spec assembly) to the genuine borrowed launch prediction
from the repository's synthetic launch fixture:

- the composed GPU-bound plan shows exact row and text parity with the
  fresh owned source plan, the execution field bound to the existing
  intended GPU launch provenance (every other dependency unchanged),
  the exact admitted row identities, input bytes and annotation linkage
  on the final bytes, the canonical spec identity, a deterministic
  repetition and an intact borrowed launch, with zero encoder dispatch,
  journal and batch writes and only isolated native token counts;
- bounded fixed refusals on the actual enriched route: a corrupted
  original, a detached native runtime record, a corrupted native
  artifact, the wire row cap before any count, and a changed second
  prediction refuse the plan;
- the shared source dependency comparison binds the same fields for
  raw and enriched, with the family policy fingerprint supplied: the
  reviewed enriched formula from the source plan passes, while the raw
  family formula, a foreign space and a foreign enriched policy refuse.

All synthetic and offline: owned 127.0.0.1 loopback, cached synthetic
native fixture, and the repository's synthetic launch fixture (genuine
borrowed unstarted prediction on null-pinned fake device nodes; no GPU
worker is started).  The only native calls permitted are isolated token
counts.  No encoder or representative claims, no publication or
snapshot, no CLI wiring, no persistent authority carrier, no change to
installed hardware.  The composed plan is unexecuted; the future
producer rebuilds the same plan under its normal authorization, journal
and lifecycle checks.  DHA NONE.
"""

import dataclasses
import hashlib
import json
import subprocess
from dataclasses import asdict

import pytest

from test_gpu_worker_launch import _prepared_fixture
from test_owned_enriched_embedding_batch_plan_composition import (  # noqa: F401
    _complete,
    _plan_args,
    _rendered,
    _request,
    journey,
)
from slaif_raggedized_helper import context_artifacts as ca
from slaif_raggedized_helper import embedding_batch_store
from slaif_raggedized_helper import (
    enriched_embedding_batch_plan as ebp,
)
from slaif_raggedized_helper import gpu_embedding_plan as plan
from slaif_raggedized_helper import gpu_embedding_worker
from slaif_raggedized_helper import gpu_worker_launch as launch
from slaif_raggedized_helper import isolated_gpu_embedding as bridge
from slaif_raggedized_helper import native_tokenizers as nt
from slaif_raggedized_helper import retrieval_representation as rr
from slaif_raggedized_helper import schema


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
    prepared = launch.prepare(**setup)
    try:
        yield j, prepared, reservation
    finally:
        prepared.close()
        reservation.close()


def _guards(monkeypatch):
    """Zero encoder dispatch, journal or batch writes; the only native
    calls are isolated token counts."""

    def forbidden(*args, **kwargs):
        raise AssertionError("planning must not publish, journal or start a GPU parent")

    monkeypatch.setattr(embedding_batch_store, "publish", forbidden)
    monkeypatch.setattr(plan.embedding_job_journal.Journal, "__init__", forbidden)
    monkeypatch.setattr(gpu_embedding_worker.GPUEmbeddingWorker, "__init__", forbidden)
    launches = []
    original = subprocess.Popen.__init__

    def only_native(process, argv, **kwargs):
        launches.append(argv)
        text = str(argv)
        assert "tokenizer_session_worker.py" in text or "tokenizer_worker.py" in text
        return original(process, argv, **kwargs)

    monkeypatch.setattr(subprocess.Popen, "__init__", only_native)
    return launches


def _requests(j, pair):
    (b1, p1, jr1, sr1, _o1, _ctx1, _srv1), (b2, p2, jr2, sr2, _o2, _ctx2, _srv2) = pair
    return (
        _request(j, j["targets"][0], b1, p1, jr1, sr1),
        _request(j, j["targets"][1], b2, p2, jr2, sr2),
    )


def _closed(requests):
    for request in requests:
        request.store.close()


def test_owned_enriched_gpu_plan_composition(owned, tmp_path, server, monkeypatch):
    """The actual fresh owned source plan binds to the borrowed launch
    with exact row/text parity, the changed execution binding, the
    canonical spec identity, a deterministic repetition, an intact
    borrowed launch, and zero encoder dispatch, journal or batch
    writes."""
    j, prepared, reservation = owned
    launches = _guards(monkeypatch)
    t1, t2 = j["targets"]
    h1 = _complete(j, t1, tmp_path, "gpu-plan-1", server)
    h2 = _complete(j, t2, tmp_path, "gpu-plan-2", server)
    assert h1[4].status == "RUNNING" and h2[4].status == "RUNNING"
    srv1, srv2 = h1[6], h2[6]
    args = _plan_args(j, [t1.chunk_id, t2.chunk_id])

    # The actual fresh owned source plan (unexecuted; the intended CPU
    # execution field).
    reqs = _requests(j, (h1, h2))
    try:
        owned_base = ebp.build(*args, requests=reqs)
    finally:
        _closed(reqs)

    reqs = _requests(j, (h1, h2))
    try:
        result = plan._build_enriched(*args, prepared, requests=reqs)
    finally:
        _closed(reqs)

    before, after = json.loads(owned_base.plan_bytes), json.loads(result.plan_bytes)
    assert launches
    assert result.texts == owned_base.texts
    assert before["rows"] == after["rows"]
    # The borrowed launch changes exactly one dependency: the execution
    # field bound to the existing intended GPU launch provenance.
    for key in after["dependencies"]:
        if key != "execution_fingerprint":
            assert after["dependencies"][key] == before["dependencies"][key]
    assert (
        before["dependencies"]["execution_fingerprint"]
        != after["dependencies"]["execution_fingerprint"]
    )
    assert result.execution_fingerprint == hashlib.sha256(result.predicted_record).hexdigest()
    assert after["dependencies"]["execution_fingerprint"] == result.execution_fingerprint
    assert (
        result.intended_execution_fingerprint
        == schema.EmbeddingExecution(definition=j["d"], device="gpu", dtype="fp16").fingerprint()
    )
    # Exact admitted row identities, input bytes and annotation linkage
    # on the final bytes.
    for i, (target, handle) in enumerate(((t1, h1), (t2, h2))):
        outcome = handle[4]
        text = _rendered(j["rev_a"].source.title, target.heading_path, handle[5], target.text)
        scope = outcome.accepted.enriched_scope
        identity = dict(
            revision_id=target.revision_id,
            extraction_id=target.extraction_id,
            chunk_id=target.chunk_id,
            source=j["rev_a"].source.model_dump(mode="json"),
            scope=scope.model_dump(mode="json"),
            variant="enriched",
            provenance=rr.ENRICHMENT_PROVENANCE,
            annotation_digest=hashlib.sha256(ca.encode_accepted(outcome.accepted)).hexdigest(),
            policy=asdict(rr.EnrichedPolicy()),
            rendered_sha256=hashlib.sha256(text.encode()).hexdigest(),
        )
        row = after["rows"][i]
        assert (
            row["representation_id"]
            == hashlib.sha256(
                json.dumps(
                    identity, sort_keys=True, ensure_ascii=True, separators=(",", ":")
                ).encode()
            ).hexdigest()
        )
        assert row["rendered_sha256"] == hashlib.sha256(text.encode()).hexdigest()
        assert (
            row["input_sha256"]
            == hashlib.sha256(
                json.dumps([text, None], ensure_ascii=True, separators=(",", ":")).encode()
            ).hexdigest()
        )
        assert row["source_scope_sha256"] == schema.fingerprint(
            dict(kind="embedding-source-scope-v1", scope=scope.model_dump(mode="json"))
        ).removeprefix("sha256:")
        assert row["token_count"] == nt.count(j["t"], j["runtime"], text).count
    # Canonical spec identity on the final bytes; deterministic
    # repetition with a fresh request on the verified evidence; no new
    # annotation transport on the plan path.
    assert result.spec == plan.embedding_job_journal.make_spec(result.plan_bytes)
    reqs = _requests(j, (h1, h2))
    try:
        again = plan._build_enriched(*args, prepared, requests=reqs)
    finally:
        _closed(reqs)
    assert again == result
    assert srv1.count("/v1/responses") == 1 and srv2.count("/v1/responses") == 1
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.space_id = "x"
    reservation.assert_owned()
    prepared.revalidate()


def test_owned_enriched_gpu_plan_refuses_launch_mismatches(owned, tmp_path, server, monkeypatch):
    """Bounded fixed refusals on the actual enriched route: a corrupted
    original, a detached native runtime record, a corrupted native
    artifact, the wire row cap before any count, and a changed second
    prediction."""
    j, prepared, reservation = owned
    _guards(monkeypatch)
    t1, t2 = j["targets"]
    h1 = _complete(j, t1, tmp_path, "gpu-ref-1", server)
    h2 = _complete(j, t2, tmp_path, "gpu-ref-2", server)
    args = _plan_args(j, [t1.chunk_id, t2.chunk_id])

    # (a) A corrupted original: the validated original bundle refuses.
    blob = j["store"].root / "blobs" / j["rev_a"].blob
    old = blob.read_bytes()
    blob.write_bytes(b"corrupt")
    try:
        reqs = _requests(j, (h1, h2))
        try:
            with pytest.raises(plan.PlanError):
                plan._build_enriched(*args, prepared, requests=reqs)
        finally:
            _closed(reqs)
    finally:
        blob.write_bytes(old)

    # (b) A detached native runtime record refuses the prediction.
    predicted, _ = plan._prediction(prepared, j["runtime"])
    with pytest.raises(bridge.SessionRefused):
        bridge.validate_record(predicted.execution_record, predicted.native_runtime_record + b" ")

    # (c) A corrupted native artifact refuses the launch binding.
    artifact = j["root"] / "tokenizer.json"
    original = artifact.read_bytes()
    artifact.write_bytes(b"corrupted")
    try:
        reqs = _requests(j, (h1, h2))
        try:
            with pytest.raises(plan.PlanError):
                plan._build_enriched(*args, prepared, requests=reqs)
        finally:
            _closed(reqs)
    finally:
        artifact.write_bytes(original)
    prepared.revalidate()

    # (d) The wire row cap refuses before any count.
    pin = launch._pin_devices
    real_build = ebp.build
    alt = tmp_path / "alt"
    alt.mkdir()
    setup, alt_reservation = _prepared_fixture(alt, monkeypatch)
    setup.update(
        artifact_root=str(j["root"]),
        manifest=j["manifest"],
        definition=j["d"],
        tokenizer=j["t"],
        inventory_id=j["inventory"],
        wire_policy=plan.wire.Policy(max_rows=1),
    )
    prepared_alt = launch.prepare(**setup)
    try:

        def forbidden_source(*values, **kwargs):
            raise AssertionError("count must not start")

        monkeypatch.setattr(ebp, "build", forbidden_source)
        reqs = _requests(j, (h1, h2))
        try:
            with pytest.raises(plan.PlanError):
                plan._build_enriched(*args, prepared_alt, requests=reqs)
        finally:
            _closed(reqs)
        alt_reservation.assert_owned()
    finally:
        prepared_alt.close()
        alt_reservation.close()
    monkeypatch.setattr(launch, "_pin_devices", pin)
    monkeypatch.setattr(ebp, "build", real_build)

    # (e) A changed second prediction refuses the fresh recheck.
    real = plan._prediction
    calls = []

    def changed(*values):
        result = real(*values)
        calls.append(result)
        if len(calls) == 2:
            return dataclasses.replace(result[0], space_id="0" * 64), result[1]
        return result

    monkeypatch.setattr(plan, "_prediction", changed)
    reqs = _requests(j, (h1, h2))
    try:
        with pytest.raises(plan.PlanError):
            plan._build_enriched(*args, prepared, requests=reqs)
    finally:
        _closed(reqs)
    assert len(calls) == 2
    reservation.assert_owned()


def test_owned_enriched_gpu_plan_policy_identity_and_binding(owned, tmp_path, server, monkeypatch):
    """The batch policy binds the enriched plan identity; the shared
    source dependency comparison passes the reviewed enriched formula
    and refuses the raw family formula, a foreign space and a foreign
    enriched policy; an invalid purpose refuses at the preflight
    boundary before any launch observation."""
    j, prepared, reservation = owned
    _guards(monkeypatch)
    t1, t2 = j["targets"]
    h1 = _complete(j, t1, tmp_path, "gpu-pol-1", server)
    h2 = _complete(j, t2, tmp_path, "gpu-pol-2", server)
    args = _plan_args(j, [t1.chunk_id, t2.chunk_id])

    # The batch policy is bound into the enriched plan identity.
    reqs = _requests(j, (h1, h2))
    try:
        first = plan._build_enriched(*args, prepared, requests=reqs)
    finally:
        _closed(reqs)
    reqs = _requests(j, (h1, h2))
    try:
        changed = plan._build_enriched(
            *args,
            prepared,
            requests=reqs,
            batch_policy=rr.BatchPolicy(max_items=127),
        )
    finally:
        _closed(reqs)
    assert first.spec.job_id != changed.spec.job_id
    assert first.texts == changed.texts

    # The shared source dependency comparison: the same bound fields for
    # raw and enriched, with the family policy fingerprint supplied.
    reqs = _requests(j, (h1, h2))
    try:
        owned_base = ebp.build(*args, requests=reqs)
    finally:
        _closed(reqs)
    dep = json.loads(owned_base.plan_bytes)["dependencies"]
    prediction, record = plan._prediction(prepared, j["runtime"])
    legacy = dep["execution_fingerprint"]
    plan._bind_source(
        dep,
        prediction,
        record,
        legacy,
        j["inventory"],
        representation_policy_fingerprint=ebp._enriched_policy_fingerprint(
            rr.EnrichedPolicy(), rr.BatchPolicy()
        ),
    )
    with pytest.raises(ValueError):
        plan._bind_source(
            dep, prediction, record, legacy, j["inventory"], rr.Policy(), rr.BatchPolicy()
        )
    with pytest.raises(ValueError):
        plan._bind_source(
            dep,
            dataclasses.replace(prediction, space_id="0" * 64),
            record,
            legacy,
            j["inventory"],
            representation_policy_fingerprint=ebp._enriched_policy_fingerprint(
                rr.EnrichedPolicy(), rr.BatchPolicy()
            ),
        )
    with pytest.raises(ValueError):
        plan._bind_source(
            dep,
            prediction,
            record,
            legacy,
            j["inventory"],
            representation_policy_fingerprint=ebp._enriched_policy_fingerprint(
                rr.EnrichedPolicy(max_tokens=512), rr.BatchPolicy()
            ),
        )
    # The preflight boundary: an invalid purpose refuses before any
    # launch observation.
    reqs = _requests(j, (h1, h2))
    try:
        with pytest.raises(plan.PlanError):
            plan._build_enriched(*args, prepared, requests=reqs, purpose="invalid")
    finally:
        _closed(reqs)
    reservation.assert_owned()
    prepared.revalidate()
