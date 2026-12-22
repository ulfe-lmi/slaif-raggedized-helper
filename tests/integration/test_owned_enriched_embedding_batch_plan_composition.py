"""Owned enriched batch-plan composition witness
(PAR-011-OWNED-ENRICHED-BATCH-PLAN-A).

ONE actual combined seam over the reviewed actual synthetic owner fixture:
the revalidated original-backed ingestion bundle (exact admitted revision
and native chunk values) bound to each exact owner request before planning,
the verified owner-to-render adapter
(``enriched_retrieval._owned_enriched_render`` over the completed and
reopened verified evidence on the isolated cached native tokenizer
fixture), and the verified counted-row projection through the canonical
plan/spec assembly
(``enriched_embedding_batch_plan.build``):

- real completed/reopened enrichment yields an immutable unexecuted
  enriched plan whose rows are the exact source-bound eight-field rows:
  independently recomputed rendered text (Architecture 11.1 order),
  representation identity (the actual accepted-member digest as
  annotation provenance), restrictive owner scope fingerprint, native
  input digest and actual fixture count, with the exact enriched and
  batch policies bound into the dependencies under the pinned distinct
  policy identity, the canonical plan/spec fingerprints and the
  deterministic repetition on the verified evidence;
- the normal raw plan over the same bundle stays byte-stable across
  calls and carries the distinct raw policy identity and rows; the
  original bytes stay unchanged and no new annotation transport is
  issued on the plan path (the current annotation policy is observed by
  the owner gate on the same live path through the request's bounded
  observation);
- bounded fixed refusals before any plan: a mismatched admitted original
  and a tampered full target value (fragment coordinate) refuse at the
  bundle binding before any count; a terminal rejected job and a stale
  current-policy observation on the actual owner route refuse with no
  tokenizer invocation, no new transport and unaltered durable accepted
  evidence; a wrong request container and an oversized request tuple
  refuse at the container preflight before any request is iterated; a
  total codepoint limit under the batch policy refuses the plan after
  the accumulated rows exceed it.

All synthetic and offline: owned 127.0.0.1 loopback, cached synthetic
native fixture, no external network, product services, real keys, GPU or
model downloads.  No encoder or representative claims, no publication or
snapshot, no CLI wiring, no persistent authority carrier.  DHA NONE.
"""

import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_embedding_artifacts import setup_tree, write_config  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
    make_builder,
    make_generator,
)
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from slaif_raggedized_helper import context_artifacts as ca  # noqa: E402
from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import embedding_artifacts  # noqa: E402
from slaif_raggedized_helper import embedding_batch_plan as plan  # noqa: E402
from slaif_raggedized_helper import embedding_batch_store as batch  # noqa: E402
from slaif_raggedized_helper import embedding_space as space  # noqa: E402
from slaif_raggedized_helper import embedding_vectors  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    enriched_embedding_batch_plan as ebp,
)
from slaif_raggedized_helper import jobs  # noqa: E402
from slaif_raggedized_helper import native_tokenizers as nt  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402
from slaif_raggedized_helper import schema  # noqa: E402
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    OriginalStore,
    parse_manifest,
)

DOC = "# Heading\n\n" + "\n\n".join("hello world. " * 30 for _ in range(15)) + "\n"


def _store(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    raw = DOC.encode("utf-8")
    (root / "a").write_bytes(raw)
    (root / "b").write_bytes(raw)

    def source(name, raw, labels):
        return dict(
            logical_id=name,
            relative_path=name,
            display_uri=f"urn:owned-{name}",
            corpus="ctx",
            access_labels=list(labels),
            processing_approved=True,
            redistribution_rights="allowed",
            media_type="text/markdown",
            version="1",
            size=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
        )

    sources = parse_manifest(
        json.dumps(
            dict(
                schema_version=1,
                sources=[
                    source("a", raw, ("internal",)),
                    source("b", raw, ("internal", "restricted")),
                ],
            )
        ).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    return store, [store.admit(root, s) for s in sources]


@pytest.fixture
def journey(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    root = tmp_path / "model"
    manifest = setup_tree(root)
    write_config(root, manifest, "tokenizer", paths[0].read_bytes())
    raw = json.dumps(manifest).encode()
    inv = embedding_artifacts.verify_artifacts(raw, root)
    files = {x.role: x for x in inv.files}
    d = schema.EmbeddingDefinition(
        model_name="BAAI/bge-m3",
        checkpoint_revision=inv.model_revision,
        checkpoint_sha256=files["weights"].sha256,
        tokenizer_revision=inv.model_revision,
        pooling="cls",
        dimensions=1024,
    )
    t = nt.Definition(
        root / "tokenizer.json",
        files["tokenizer"].sha256,
        "0.21.4",
        "bge_representation",
        inv.model_revision,
        "identity",
    )
    store, (rev_a, rev_b) = _store(tmp_path)
    try:
        defs = (make(paths[0], "bge_body"), t, make(paths[1], "reranker_pair"))
        metadata, members, item, result = make_bundle(store, rev_a, defs, runtime)
        assert len(result.chunks) >= 2
        yield dict(
            store=store,
            rev_a=rev_a,
            rev_b=rev_b,
            registry=p.Registry((rev_a,), (item.dependency,), item.blocks),
            blocks=item.blocks,
            extraction_id=item.dependency.extraction_id,
            targets=(result.chunks[0], result.chunks[1]),
            metadata=metadata,
            members=members,
            manifest=raw,
            root=root,
            d=d,
            t=t,
            inventory=inv.inventory_id,
            runtime=runtime,
        )
    finally:
        store.close()


def _rendered(title, heading_path, description, chunk_text):
    """The exact Architecture 11.1 render order (donor seam formula)."""
    parts = [title, *heading_path, description, chunk_text]
    parts = [x for x in parts[:-1] if x] + [parts[-1]]
    return "\n\n".join(parts)


def _rendered_length(title, heading_path, description, chunk_text):
    parts = [title, *heading_path, description, chunk_text]
    parts = [x for x in parts[:-1] if x] + [parts[-1]]
    return sum(len(x) for x in parts) + 2 * (len(parts) - 1)


def _forbidden_session(monkeypatch):
    reached = []

    def forbidden(*args, **kwargs):
        reached.append(True)
        raise AssertionError("tokenizer worker reached")

    monkeypatch.setattr(rr, "Session", forbidden)
    return reached


def _complete(j, target, tmp_path, name, server, needs_review=False):
    """Dispatch, complete and publish one owned annotation target on the
    reviewed actual synthetic owner fixture; return the owned handles."""
    builder = make_builder(j["registry"], model=v2.MODEL_ROUTE)
    support = v2._widest_source_fragment(target)
    ctx = v2._grounded_context(support)
    srv = server(
        v2._completed_scenario(
            [
                v2._message_item(
                    f"m_{name}",
                    v2._annotation_json(ctx, [support.block_id], needs_review=needs_review),
                )
            ]
        )
    )
    generator, _ = make_generator(srv.url)
    built, plan = v2._plan_for(builder, j["rev_a"], j["extraction_id"], j["blocks"], target)
    journal_root = v2._journal_root(tmp_path, f"journal-{name}")
    store_root = v2._store_root(tmp_path, f"store-{name}")
    store_pub = derived_store.Store(store_root)
    try:
        with v2._dispatch(
            journal_root,
            plan.plan_bytes,
            builder,
            generator,
            rev_a=j["rev_a"],
            registry=j["registry"],
            blocks=j["blocks"],
            target=target,
        ) as outcome:
            if outcome.status == "RUNNING":
                with outcome.publish(store_pub):
                    pass
    finally:
        store_pub.close()
    return builder, plan, journal_root, store_root, outcome, ctx, srv


def _request(
    j,
    target,
    builder,
    plan,
    journal_root,
    store_root,
    *,
    original=None,
    target_override=None,
    policy=v2.POLICY,
    runtime=None,
    observation=None,
):
    return ebp.OwnerRequest(
        journal_root,
        plan.plan_bytes,
        builder,
        original=original if original is not None else j["rev_a"],
        registry=j["registry"],
        approved_blocks=j["blocks"],
        target=target_override if target_override is not None else target,
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=policy,
        runtime=runtime,
        policy_observation=observation,
        store=derived_store.Store(store_root),
    )


def _plan_args(j, ids):
    return (
        j["store"],
        j["metadata"],
        j["members"],
        ids,
        j["manifest"],
        j["root"],
        j["d"],
        j["t"],
        j["inventory"],
        j["runtime"],
    )


def test_owned_enriched_plan_composition(journey, tmp_path, server):
    """Real completed/reopened enrichment yields the exact source-bound
    plan rows, canonical plan/spec fingerprints, a byte-stable raw plan,
    the unchanged original and no new annotation transport."""
    j = journey
    t1, t2 = j["targets"]
    b1, p1, jr1, sr1, o1, ctx1, srv1 = _complete(j, t1, tmp_path, "own-plan-1", server)
    b2, p2, jr2, sr2, o2, ctx2, srv2 = _complete(j, t2, tmp_path, "own-plan-2", server)
    assert o1.status == "RUNNING" and o2.status == "RUNNING"
    assert srv1.count("/v1/responses") == 1
    assert srv2.count("/v1/responses") == 1
    dig1 = hashlib.sha256(ca.encode_accepted(o1.accepted)).hexdigest()
    dig2 = hashlib.sha256(ca.encode_accepted(o2.accepted)).hexdigest()
    observed = {"policies": []}

    def observe():
        observed["policies"].append(v2.POLICY)
        return v2.POLICY

    req1 = _request(j, t1, b1, p1, jr1, sr1, observation=observe)
    req2 = _request(j, t2, b2, p2, jr2, sr2)
    try:
        prepared = ebp.build(*_plan_args(j, [t1.chunk_id, t2.chunk_id]), requests=(req1, req2))
    finally:
        req1.store.close()
        req2.store.close()

    # Deterministic repetition on the verified evidence: one live
    # annotation ownership at a time, no new transport.
    req1 = _request(j, t1, b1, p1, jr1, sr1)
    req2 = _request(j, t2, b2, p2, jr2, sr2)
    try:
        again = ebp.build(*_plan_args(j, [t1.chunk_id, t2.chunk_id]), requests=(req1, req2))
    finally:
        req1.store.close()
        req2.store.close()
    assert again.plan_bytes == prepared.plan_bytes
    assert again.texts == prepared.texts
    assert srv1.count("/v1/responses") == 1
    assert srv2.count("/v1/responses") == 1
    # The current annotation policy was observed by the owner gate on the
    # same live owner path through the request's bounded observation.
    assert observed["policies"] and set(observed["policies"]) == {v2.POLICY}

    # Canonical plan/spec identity with the pinned distinct policy
    # identity binding the exact enriched and batch policies.
    obj = json.loads(prepared.plan_bytes)
    assert obj["format"] == "embedding-job-plan-v1"
    assert obj["purpose"] == "prepare"
    admitted = space.admit(j["manifest"], j["root"], j["d"], j["t"], j["inventory"])
    policy, bp = rr.EnrichedPolicy(), rr.BatchPolicy()

    def strip(x):
        return x.removeprefix("sha256:")

    assert obj["dependencies"] == dict(
        space_id=admitted.space_id,
        inventory_id=j["inventory"],
        definition_fingerprint=strip(j["d"].fingerprint()),
        execution_fingerprint=strip(
            schema.EmbeddingExecution(definition=j["d"], device="cpu", dtype="fp32").fingerprint()
        ),
        tokenizer_sha256=j["t"].sha256,
        normalization_policy_id=embedding_vectors.POLICY_ID,
        representation_policy_fingerprint=strip(
            schema.fingerprint(
                dict(
                    kind="embedding-enriched-representation-policy-v1",
                    enriched_policy=asdict(policy),
                    batch_policy=asdict(bp),
                )
            )
        ),
    )
    assert obj["codec_policy_fingerprint"] == batch.POLICY.fingerprint()

    # Exact source-bound rows: independent identity, scope, native input
    # and actual fixture count recomputation.
    for i, (target, outcome, digest, ctx) in enumerate(
        ((t1, o1, dig1, ctx1), (t2, o2, dig2, ctx2))
    ):
        text = _rendered(j["rev_a"].source.title, target.heading_path, ctx, target.text)
        scope = outcome.accepted.enriched_scope
        identity = dict(
            revision_id=target.revision_id,
            extraction_id=target.extraction_id,
            chunk_id=target.chunk_id,
            source=j["rev_a"].source.model_dump(mode="json"),
            scope=scope.model_dump(mode="json"),
            variant="enriched",
            provenance=rr.ENRICHMENT_PROVENANCE,
            annotation_digest=digest,
            policy=asdict(policy),
            rendered_sha256=hashlib.sha256(text.encode()).hexdigest(),
        )
        representation_id = hashlib.sha256(
            json.dumps(identity, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()
        ).hexdigest()
        count = nt.count(j["t"], j["runtime"], text)
        assert prepared.texts[i] == text
        assert obj["rows"][i] == dict(
            chunk_id=target.chunk_id,
            revision_id=target.revision_id,
            extraction_id=target.extraction_id,
            representation_id=representation_id,
            rendered_sha256=hashlib.sha256(text.encode()).hexdigest(),
            source_scope_sha256=strip(
                schema.fingerprint(
                    dict(kind="embedding-source-scope-v1", scope=scope.model_dump(mode="json"))
                )
            ),
            input_sha256=hashlib.sha256(
                json.dumps([text, None], ensure_ascii=True, separators=(",", ":")).encode()
            ).hexdigest(),
            token_count=count.count,
        )

    # Canonical spec fingerprints: the row, native input and policy
    # identities bind the retained plan.
    spec = prepared.spec
    dep = obj["dependencies"]
    assert spec.version == 1 and spec.kind == "embedding"
    assert spec.purpose == "prepare"
    assert spec.configuration.model == "sha256:" + dep["inventory_id"]
    assert spec.configuration.encoder == "sha256:" + dep["space_id"]
    assert spec.configuration.runtime == "sha256:" + dep["execution_fingerprint"]
    assert spec.configuration.policy == schema.fingerprint(
        dict(
            kind="embedding-job-policy-v1",
            dependencies=dep,
            codec_policy_fingerprint=obj["codec_policy_fingerprint"],
        )
    )
    for i, row in enumerate(obj["rows"]):
        assert spec.inputs[i].ref == "sha256:" + row["representation_id"]
        assert spec.inputs[i].fingerprint == schema.fingerprint(
            dict(kind="embedding-job-row-v1", row=row)
        )

    # The normal raw plan over the same bundle stays byte-stable and
    # carries the distinct raw policy identity and rows.
    raw_args = _plan_args(j, [t1.chunk_id, t2.chunk_id])
    raw1 = plan.build(*raw_args)
    assert raw1 == plan.build(*raw_args)
    raw_obj = json.loads(raw1.plan_bytes)
    assert raw1.plan_bytes != prepared.plan_bytes
    assert (
        raw_obj["dependencies"]["representation_policy_fingerprint"]
        != (dep["representation_policy_fingerprint"])
    )
    assert raw_obj["rows"] != obj["rows"]

    # The original bytes stay unchanged.
    _, raw = j["store"].read_verified(j["rev_a"].revision_id, max_bytes=2**20)
    assert hashlib.sha256(raw).hexdigest() == j["rev_a"].source.sha256


def test_owned_enriched_plan_refuses_mismatched_owner_and_stale_or_rejected(
    journey, tmp_path, server, monkeypatch
):
    """Bounded fixed refusals: a mismatched admitted original and a
    tampered full target value refuse at the bundle binding before any
    count; a terminal rejected job and a stale current-policy observation
    on the actual owner route refuse with no tokenizer invocation, no new
    transport and unaltered durable accepted evidence; a wrong request
    container and an oversized request tuple refuse at the container
    preflight before any request is iterated."""
    j = journey
    t1, _t2 = j["targets"]
    b1, p1, jr1, sr1, o1, ctx1, srv1 = _complete(j, t1, tmp_path, "own-plan-ref", server)
    assert o1.status == "RUNNING"
    assert srv1.count("/v1/responses") == 1

    # (a) Mismatched admitted original: the request's original differs
    #     from the exact admitted bundle revision; the bundle binding
    #     refuses before any count or owner reopen.
    reached = _forbidden_session(monkeypatch)
    req = _request(j, t1, b1, p1, jr1, sr1, original=j["rev_b"])
    try:
        with pytest.raises(ebp.PlanError):
            ebp.build(*_plan_args(j, [t1.chunk_id]), requests=(req,))
    finally:
        req.store.close()
    assert not reached
    assert srv1.count("/v1/responses") == 1

    # (b) Tampered full target value: a fragment coordinate differs from
    #     the validated bundle row; the full-value match refuses before
    #     any count or owner reopen.
    tampered = t1.model_copy(update={"text_sha256": "0" * 64})
    assert tampered.model_dump(mode="json") != t1.model_dump(mode="json")
    req = _request(j, t1, b1, p1, jr1, sr1, target_override=tampered)
    try:
        with pytest.raises(ebp.PlanError):
            ebp.build(*_plan_args(j, [t1.chunk_id]), requests=(req,))
    finally:
        req.store.close()
    assert not reached
    assert srv1.count("/v1/responses") == 1

    # (c) A terminal rejected job: the review-required fixture persists
    #     the fixed terminal raw-only state; the actual owner route
    #     refuses before any tokenizer invocation with no new transport.
    reached = _forbidden_session(monkeypatch)
    srv_rej = server(
        v2._completed_scenario(
            [
                v2._message_item(
                    "m_own_plan_rej",
                    v2._annotation_json(
                        ctx1,
                        [v2._widest_source_fragment(t1).block_id],
                        needs_review=True,
                    ),
                )
            ]
        )
    )
    generator_rej, _ = make_generator(srv_rej.url)
    journal_rej = v2._journal_root(tmp_path, "journal-own-plan-rej")
    store_rej_root = v2._store_root(tmp_path, "store-own-plan-rej")
    store_pub = derived_store.Store(store_rej_root)
    try:
        with v2._dispatch(
            journal_rej,
            p1.plan_bytes,
            b1,
            generator_rej,
            rev_a=j["rev_a"],
            registry=j["registry"],
            blocks=j["blocks"],
            target=t1,
        ) as out:
            assert out.status == "REJECTED"
            assert out.accepted is None
        req = _request(j, t1, b1, p1, journal_rej, store_rej_root)
        try:
            with pytest.raises(ebp.PlanError):
                ebp.build(*_plan_args(j, [t1.chunk_id]), requests=(req,))
        finally:
            req.store.close()
    finally:
        store_pub.close()
    assert not reached
    assert srv_rej.count("/v1/responses") == 1

    # (d) A stale current-policy observation on the actual owner route:
    #     the verified COMPLETE evidence with an observation that no
    #     longer matches the bound plan refuses before any tokenizer
    #     invocation, leaving the durable accepted evidence unaltered.
    reached = _forbidden_session(monkeypatch)

    def durable_evidence(store):
        handle = jobs.AnnotationJournal(jr1).own(p1.plan_bytes)
        with handle:
            envelope, _ = handle.read()
            output = handle.verified_output(store)
            data = store.load(output.ref[7:]).members[0].data
        return envelope, data

    pre_store = derived_store.Store(sr1)
    try:
        before = durable_evidence(pre_store)
    finally:
        pre_store.close()

    def stale():
        return v2.POLICY_OTHER

    req = _request(j, t1, b1, p1, jr1, sr1, observation=stale)
    try:
        with pytest.raises(ebp.PlanError):
            ebp.build(*_plan_args(j, [t1.chunk_id]), requests=(req,))
    finally:
        req.store.close()
    assert not reached
    assert srv1.count("/v1/responses") == 1

    # (e) A wrong request container and an oversized request tuple
    #     refuse at the container preflight before any request is
    #     iterated.
    reached = _forbidden_session(monkeypatch)
    iterations = [0]

    class _ProbeList(list):
        def __iter__(self):
            iterations[0] += 1
            return super().__iter__()

    probe1 = _request(j, t1, b1, p1, jr1, sr1)
    probe2 = _request(j, t1, b1, p1, jr1, sr1)
    try:
        with pytest.raises(ebp.PlanError):
            ebp.build(*_plan_args(j, [t1.chunk_id]), requests=_ProbeList([probe1]))
        assert iterations[0] == 0
        with pytest.raises(ebp.PlanError):
            ebp.build(
                *_plan_args(j, [t1.chunk_id]),
                requests=(probe1, probe2),
            )
    finally:
        probe1.store.close()
        probe2.store.close()
    assert not reached
    assert srv1.count("/v1/responses") == 1
    post_store = derived_store.Store(sr1)
    try:
        assert durable_evidence(post_store) == before
    finally:
        post_store.close()


def test_owned_enriched_plan_refuses_total_limit(journey, tmp_path, server):
    """One relevant limit: the batch policy total codepoint limit refuses
    the plan when the accumulated enriched rows exceed it, while each row
    alone stays inside its per-row bounds."""
    j = journey
    t1, t2 = j["targets"]
    b1, p1, jr1, sr1, o1, ctx1, _srv1 = _complete(j, t1, tmp_path, "own-plan-lim-1", server)
    b2, p2, jr2, sr2, o2, ctx2, _srv2 = _complete(j, t2, tmp_path, "own-plan-lim-2", server)
    assert o1.status == "RUNNING" and o2.status == "RUNNING"
    length1 = _rendered_length(j["rev_a"].source.title, t1.heading_path, ctx1, t1.text)
    length2 = _rendered_length(j["rev_a"].source.title, t2.heading_path, ctx2, t2.text)
    limit = length1 + length2 - 1
    assert length1 <= limit and length2 <= limit
    req1 = _request(j, t1, b1, p1, jr1, sr1)
    req2 = _request(j, t2, b2, p2, jr2, sr2)
    try:
        with pytest.raises(ebp.PlanError):
            ebp.build(
                *_plan_args(j, [t1.chunk_id, t2.chunk_id]),
                requests=(req1, req2),
                batch_policy=rr.BatchPolicy(max_total_codepoints=limit),
            )
    finally:
        req1.store.close()
        req2.store.close()
