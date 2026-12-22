"""Owned enriched stored-row composition witness
(PAR-011-OWNED-ENRICHED-STORED-ROW-A).

ONE actual combined seam over the reviewed actual synthetic owner
fixture: the revalidated original-backed ingestion bundle (exact
admitted revision, blocks and native chunk values), the live accepted
annotation owner reopened through the count-free read-side adapter
(``enriched_retrieval._owned_enriched_text``) and the existing store
admission of the exact stored batch (``embedding_batch_store.load``),
composed by ``enriched_snapshot_source_rows.load_owned_enriched_row``:

- one real positive construction on an owned synthetic accepted source
  with exact stored supplied vectors: the selected original target,
  revision, extraction, original metadata and chunk policy bound to the
  internal expected row declaration, the partition ID bound to the
  original reopened authorized scope, the current policy observation and
  reader scope on the live owner path, the caller-expected space ID and
  definition fingerprint bound against the stored dependencies as at the
  raw group admission, the freshly owned representation identity,
  canonical native input digest, rendered digest and restrictive scope
  bound to the same eight batch-row fields, the native count as the
  previously admitted stored value, the existing common bound-row view
  with one enriched rendered input for the later dense and lexical
  consumers and the original source span content for the answer path,
  the exact positional dense row bytes for the dependent group/index
  builder, the current annotation policy observed by the owner gate,
  zero tokenizer startup on the read side, no new annotation transport
  and deterministic repetition on the verified evidence;
- bounded content-free refusals of the expected row, the annotation or
  the vector-position mismatch while the original, durable context and
  batch remain readable: each of the eight batch-row field bindings,
  the original metadata and batch metadata digests, the execution
  fingerprint, the caller-expected space ID and definition fingerprint,
  the partition ID over the original reopened authorized scope, the
  declared vector position (a mismatched stored row at a declared
  position, an out-of-range position, a negative position and a Boolean
  position), a wrong annotation target over the row's chunk, a terminal
  rejected job and the stale current policy observation on the actual
  owner route, with no tokenizer start, no new transport and unaltered
  durable accepted evidence; the reader gate refuses a scope the
  supplied grants do not cover, and the boundary checks refuse before
  any store access;
- the read-side entry spawns no worker and publishes nothing.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, cached synthetic native fixture, no external network,
product services, real keys, GPU or model downloads.  The native count
in the synthetic setup establishes the expected stored rows; the
read-side entry under test covers no worker startup.  No raw entry
changes, no encoder dispatch, no row-map or snapshot admission, no CLI
wiring or representative claim.  Encoder and representative results
NOT_RUN.  DHA NONE.
"""

import dataclasses
import hashlib
import json
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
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
from slaif_raggedized_helper import embedding_batch_store as bs  # noqa: E402
from slaif_raggedized_helper import embedding_vectors  # noqa: E402
from slaif_raggedized_helper import enriched_retrieval as er  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_source_rows as esr,
)
from slaif_raggedized_helper import ingestion_store  # noqa: E402
from slaif_raggedized_helper import jobs  # noqa: E402
from slaif_raggedized_helper import native_tokenizers as nt  # noqa: E402
from slaif_raggedized_helper import provenance_records as p  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_rows as rrs  # noqa: E402
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402
from slaif_raggedized_helper import schema  # noqa: E402
from slaif_raggedized_helper import vector_codec  # noqa: E402
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    OriginalStore,
    parse_manifest,
)

DOC = "# Heading\n\n" + "\n\n".join("hello world. " * 30 for _ in range(15)) + "\n"

SPACE_ID = "a" * 64
DEFINITION_FINGERPRINT = "sha256:" + "c" * 64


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


def digest(data):
    return hashlib.sha256(data).hexdigest()


def wire(obj):
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _rendered(title, heading_path, description, chunk_text):
    """The exact Architecture 11.1 render order (donor seam formula)."""
    parts = [title, *heading_path, description, chunk_text]
    return "\n\n".join([x for x in parts[:-1] if x] + [parts[-1]])


def _identity(value, annotation_digest):
    """The pinned separate enriched identity formula (donor seam)."""
    identity = dict(
        revision_id=value.revision_id,
        extraction_id=value.extraction_id,
        chunk_id=value.chunk_id,
        source=value.source.model_dump(mode="json"),
        scope=value.scope.model_dump(mode="json"),
        variant="enriched",
        provenance=rr.ENRICHMENT_PROVENANCE,
        annotation_digest=annotation_digest,
        policy=asdict(rr.EnrichedPolicy()),
        rendered_sha256=value.rendered_sha256,
    )
    return hashlib.sha256(
        json.dumps(identity, sort_keys=True, ensure_ascii=True,
                   separators=(",", ":")).encode()
    ).hexdigest()


def _forbidden_session(monkeypatch):
    reached = []

    def forbidden(*args, **kwargs):
        reached.append(True)
        raise AssertionError("tokenizer worker reached")

    monkeypatch.setattr(rr, "Session", forbidden)
    return reached


def _complete(j, target, tmp_path, name, store, server, needs_review=False):
    """Dispatch and (when accepted) publish one owned annotation target
    on the reviewed actual synthetic owner fixture; return the owned
    handles."""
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
            with outcome.publish(store):
                pass
    return builder, plan, journal_root, outcome, ctx, srv


def _durable_evidence(journal_root, plan_bytes, store):
    handle = jobs.AnnotationJournal(journal_root).own(plan_bytes)
    with handle:
        envelope, _ = handle.read()
        output = handle.verified_output(store)
        data = store.load(output.ref[7:]).members[0].data
    return envelope, data


@pytest.fixture
def journey(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    store, (rev_a, rev_b) = _store(tmp_path)
    try:
        defs = (make(paths[0], "bge_body"), make(paths[0], "bge_representation"),
                make(paths[1], "reranker_pair"))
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
            defs=defs,
            runtime=runtime,
        )
    finally:
        store.close()


@pytest.fixture
def world(journey, tmp_path, server):
    derived = derived_store.Store(v2._store_root(tmp_path, "derived"))
    t1, t2 = journey["targets"]
    try:
        h1 = _complete(journey, t1, tmp_path, "own-row-1", derived, server)
        h2 = _complete(journey, t2, tmp_path, "own-row-2", derived, server)
        assert h1[3].status == "RUNNING" and h2[3].status == "RUNNING"
        assert h1[5].count("/v1/responses") == 1
        assert h2[5].count("/v1/responses") == 1
        bundle_id = ingestion_store.publish(journey["store"], derived,
                                            journey["metadata"], journey["members"])
        bundle = ingestion_store.load(journey["store"], derived, bundle_id)
        # The partition over the original reopened authorized scope
        # (the same partition formula as the raw group).
        scope_dump = bundle.scope.model_dump(mode="json")
        partition = schema.fingerprint(dict(
            schema=1, corpus=scope_dump["corpus"], version=scope_dump["version"],
            labels=scope_dump["labels"]))
        # Synthetic setup: the native count on the cached fixture
        # establishes the expected stored rows; the read-side entry
        # under test starts no worker.
        rows, reps = [], []
        for handle, target in ((h1, t1), (h2, t2)):
            builder, plan, journal_root, outcome, ctx, srv = handle
            rep = er._owned_enriched_render(
                journal_root, plan.plan_bytes, builder,
                original=journey["rev_a"], registry=journey["registry"],
                approved_blocks=journey["blocks"], target=target,
                grants=GRANTS_OK, restrictions=None,
                template_id=TEMPLATE_ID, policy=v2.POLICY,
                store=derived, definition=journey["defs"][1],
                native_runtime=journey["runtime"],
            )
            assert rep.count == nt.count(journey["defs"][1], journey["runtime"], rep.text)
            rows.append(dict(
                chunk_id=rep.chunk_id,
                revision_id=rep.revision_id,
                extraction_id=rep.extraction_id,
                representation_id=rep.representation_id,
                rendered_sha256=rep.rendered_sha256,
                source_scope_sha256=schema.fingerprint(dict(
                    kind="embedding-source-scope-v1",
                    scope=rep.scope.model_dump(mode="json")))[7:],
                input_sha256=rep.count.input_sha256,
                token_count=rep.count.count,
            ))
            reps.append(rep)
        matrix = np.zeros((2, 1024), dtype="<f4")
        matrix[0, 0] = 1.0
        matrix[1, 1] = 1.0
        enc = vector_codec.encode(matrix, bs.POLICY)
        deps = dict(space_id=SPACE_ID, inventory_id="b" * 64,
                    definition_fingerprint="c" * 64, execution_fingerprint="d" * 64,
                    tokenizer_sha256=journey["defs"][1].sha256,
                    representation_policy_fingerprint=schema.fingerprint(dict(
                        kind=esr.ENRICHED_POLICY_KIND,
                        enriched_policy=asdict(rr.EnrichedPolicy()),
                        batch_policy=asdict(rr.BatchPolicy())))[7:],
                    normalization_policy_id=embedding_vectors.POLICY_ID)
        batch_obj = dict(schema=1, kind="embedding-batch-v1", dependencies=deps,
                         rows=rows, vector_container_sha256=enc.container_sha256,
                         vector_payload_sha256=enc.payload_sha256,
                         codec_policy_fingerprint=bs.POLICY.fingerprint())
        batch_metadata = wire(batch_obj)
        batch_id = bs.publish(derived, batch_metadata, enc.container)
        row = rrs.Row(
            ordinal=0, partition_id=partition, partition_row=0,
            chunk_id=t1.chunk_id, revision_id=t1.revision_id,
            extraction_id=t1.extraction_id,
            representation_id=rows[0]["representation_id"],
            rendered_sha256=rows[0]["rendered_sha256"],
            source_scope_sha256=rows[0]["source_scope_sha256"],
            input_sha256=rows[0]["input_sha256"],
            token_count=rows[0]["token_count"],
            bundle_container_id=bundle_id,
            bundle_metadata_sha256=digest(bundle.metadata_json),
            batch_container_id=batch_id,
            batch_metadata_sha256=digest(batch_metadata),
            batch_row=0,
            execution_fingerprint=deps["execution_fingerprint"],
        )
        yield dict(journey=journey, derived=derived, bundle=bundle,
                   bundle_id=bundle_id, batch_id=batch_id,
                   batch_metadata=batch_metadata, rows=rows, reps=reps,
                   matrix=matrix, row=row, handles=(h1, h2), targets=(t1, t2))
    finally:
        derived.close()


def _entry(w, row, *, grants=GRANTS_OK, restrictions=None,
           template_id=TEMPLATE_ID, policy=v2.POLICY, runtime=None,
           observation=None, builder=None, journal_root=None, plan=None,
           store=None, space_id=SPACE_ID,
           definition_fingerprint=DEFINITION_FINGERPRINT):
    h1 = w["handles"][0]
    return esr.load_owned_enriched_row(
        w["journey"]["store"], store if store is not None else w["derived"], row,
        journal_root=journal_root if journal_root is not None else h1[2],
        plan_bytes=(plan if plan is not None else h1[1]).plan_bytes,
        builder=builder if builder is not None else h1[0],
        grants=grants, restrictions=restrictions, template_id=template_id,
        policy=policy, space_id=space_id,
        definition_fingerprint=definition_fingerprint, runtime=runtime,
        policy_observation=observation,
    )


def test_owned_enriched_stored_row_positive(world, monkeypatch):
    """One real positive construction: the actual original-backed bundle,
    the live accepted owner reopen, the exact stored batch and the
    positional vector on an owned synthetic accepted source."""
    w = world
    j, t1 = w["journey"], w["targets"][0]
    h1, ctx1 = w["handles"][0], w["handles"][0][4]
    observed = {"policies": []}

    def observe():
        observed["policies"].append(v2.POLICY)
        return v2.POLICY

    pre = _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"])
    reached = _forbidden_session(monkeypatch)
    value = _entry(w, w["row"], observation=observe)
    assert not reached

    # The existing common bound-row view: the internal expected row
    # declaration, the original citation evidence and the single
    # enriched rendered input for the later dense and lexical consumers.
    assert value.bound_row.declaration == w["row"]
    assert value.bound_row.rendered_text == _rendered(j["rev_a"].source.title,
                                                      t1.heading_path, ctx1,
                                                      t1.text)
    assert value.bound_row.rendered_text == w["reps"][0].text
    assert digest(value.bound_row.rendered_text.encode("utf-8")) == w["row"].rendered_sha256
    input_hash = digest(json.dumps([value.bound_row.rendered_text, None],
                                   ensure_ascii=True, separators=(",", ":")).encode("ascii"))
    assert input_hash == w["row"].input_sha256
    assert value.bound_row.chunk_bytes == esr.raw_rows._canonical(
        t1.model_dump(mode="json"))
    assert value.bound_row.source_bytes == esr.raw_rows._canonical(
        w["bundle"].revision.source.model_dump(mode="json"))
    assert value.bound_row.scope_bytes == esr.raw_rows._canonical(
        w["bundle"].scope.model_dump(mode="json"))
    # The row's partition ID is the partition over the original reopened
    # authorized scope (the same partition formula as the raw group).
    scope_dump = w["bundle"].scope.model_dump(mode="json")
    assert w["row"].partition_id == schema.fingerprint(dict(
        schema=1, corpus=scope_dump["corpus"], version=scope_dump["version"],
        labels=scope_dump["labels"]))
    # The annotation provenance: the actual accepted-member digest bound
    # into the representation identity.
    expected_digest = hashlib.sha256(ca.encode_accepted(h1[3].accepted)).hexdigest()
    assert w["reps"][0].representation_id == _identity(w["reps"][0], expected_digest)
    assert w["row"].representation_id == w["reps"][0].representation_id
    # The original source span content for the answer path: the stored
    # span fragments reconstitute the chunk text exactly inside the
    # original blocks, and the bound row preserves that span content.
    blocks = {b.block_id: b for b in j["blocks"]}
    for fragment in t1.fragments:
        if isinstance(fragment, p.SourceFragment):
            block = blocks[fragment.block_id]
            assert block.text[fragment.start:fragment.end] == fragment.copied_text
    assert "".join(f.copied_text for f in t1.fragments
                   if isinstance(f, p.SourceFragment)) == t1.text
    assert json.loads(value.bound_row.chunk_bytes)["text"] == t1.text
    # The exact positional dense row bytes of the stored batch row.
    assert value.vector_bytes == w["matrix"][0].tobytes(order="C")
    assert len(value.vector_bytes) == 1024 * 4
    assert value.batch_metadata == w["batch_metadata"]
    assert value.normalization_policy_id == embedding_vectors.POLICY_ID
    # The current annotation policy was observed by the owner gate on
    # the same live path; no new annotation transport; the native count
    # is the previously admitted stored value.
    assert observed["policies"] == [v2.POLICY]
    assert h1[5].count("/v1/responses") == 1
    assert w["row"].token_count == w["rows"][0]["token_count"] == w["reps"][0].count.count
    # Deterministic repetition on the verified evidence.
    again = _entry(w, w["row"])
    assert again == value
    # The durable accepted evidence and the original text are preserved.
    assert _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"]) == pre
    assert ingestion_store.load(j["store"], w["derived"], w["bundle_id"])
    assert bs.load(w["derived"], w["batch_id"], w["batch_metadata"])
    v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])


def test_expected_row_mismatches_refuse(world):
    """Each eight batch-row field binding, the original metadata and
    batch metadata digests, the execution fingerprint, the
    caller-expected space/definition declarations and the partition ID
    refuse content-free while the original, durable context and batch
    remain readable."""
    w = world
    j = w["journey"]
    h1 = w["handles"][0]
    pre = _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"])
    bad_count = 3 if w["row"].token_count != 3 else 4
    for key in ("representation_id", "rendered_sha256", "source_scope_sha256",
                "input_sha256"):
        with pytest.raises(esr.EnrichedSourceRowsError):
            _entry(w, dataclasses.replace(w["row"], **{key: "f" * 64}))
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, dataclasses.replace(w["row"], token_count=bad_count))
    for key in ("bundle_metadata_sha256", "batch_metadata_sha256",
                "execution_fingerprint", "partition_id"):
        with pytest.raises(esr.EnrichedSourceRowsError):
            _entry(w, dataclasses.replace(w["row"], **{key: "f" * 64}))
    # The caller-expected space/definition declarations against the
    # stored dependencies, as at the raw group admission.
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], space_id="b" * 64)
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], definition_fingerprint="sha256:" + "e" * 64)
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], space_id="sha256:" + SPACE_ID)
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], definition_fingerprint="c" * 64)
    # A missing bundle container refuses through the actual store.
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, dataclasses.replace(w["row"], bundle_container_id="f" * 64))
    # The original, durable context and batch remain readable, and the
    # declaration is unaltered.
    assert w["row"].partition_id != "f" * 64
    assert ingestion_store.load(j["store"], w["derived"], w["bundle_id"])
    assert bs.load(w["derived"], w["batch_id"], w["batch_metadata"])
    assert _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"]) == pre


def test_vector_position_mismatch_refuses(world):
    """The declared vector position: a mismatched stored row at a
    declared position, an out-of-range position and a negative position
    refuse content-free while the original, durable context and batch
    remain readable."""
    w = world
    j = w["journey"]
    h1 = w["handles"][0]
    pre = _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"])
    # (a) The declared position holds the other chunk's stored row: the
    #     eight-field correspondence refuses.
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, dataclasses.replace(w["row"], batch_row=1))
    # (b) A negative position refuses (the nominal Row carries no
    #     parser; a negative index would select from the end).
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, dataclasses.replace(w["row"], batch_row=-1))
    # (c) An out-of-range position over the single-row batch refuses.
    enc_one = vector_codec.encode(w["matrix"][:1], bs.POLICY)
    obj = json.loads(w["batch_metadata"])
    obj["rows"] = [w["rows"][0]]
    obj["vector_container_sha256"] = enc_one.container_sha256
    obj["vector_payload_sha256"] = enc_one.payload_sha256
    single_metadata = wire(obj)
    single_id = bs.publish(w["derived"], single_metadata, enc_one.container)
    out_of_range = dataclasses.replace(w["row"], batch_container_id=single_id,
                                       batch_metadata_sha256=digest(single_metadata),
                                       batch_row=1)
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, out_of_range)
    # The original, durable context and batch remain readable, and the
    # correct declaration still binds the exact positional bytes.
    value = _entry(w, w["row"])
    assert value.vector_bytes == w["matrix"][0].tobytes(order="C")
    assert ingestion_store.load(j["store"], w["derived"], w["bundle_id"])
    assert bs.load(w["derived"], w["batch_id"], w["batch_metadata"])
    assert _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"]) == pre


def test_annotation_mismatch_refusals(world, tmp_path, server, monkeypatch):
    """A wrong annotation target over the row's chunk, a terminal
    rejected job and the stale current policy observation refuse on the
    actual owner route with no tokenizer start, no new transport and
    unaltered durable accepted evidence."""
    w = world
    j, t1, t2 = w["journey"], w["targets"][0], w["targets"][1]
    h1 = w["handles"][0]
    pre = _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"])
    original_text = t1.text
    reached = _forbidden_session(monkeypatch)
    # (a) The row selects the other chunk: the live owner gate refuses
    #     because the supplied plan is not that target's complete
    #     admission plan (fixed pre-journal refusal, no journal
    #     mutation).
    other = dataclasses.replace(
        w["row"], chunk_id=t2.chunk_id,
        representation_id=w["rows"][1]["representation_id"],
        rendered_sha256=w["rows"][1]["rendered_sha256"],
        source_scope_sha256=w["rows"][1]["source_scope_sha256"],
        input_sha256=w["rows"][1]["input_sha256"],
        token_count=w["rows"][1]["token_count"])
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, other)
    assert h1[5].count("/v1/responses") == 1
    # (b) A terminal rejected job: the review-required fixture persists
    #     the fixed terminal raw-only state; the reopen refuses before
    #     any render evidence with no new transport.
    support = v2._widest_source_fragment(t1)
    ctx1 = h1[4]
    srv_ref = server(v2._completed_scenario([v2._message_item(
        "m_own_row_ref", v2._annotation_json(ctx1, [support.block_id],
                                             needs_review=True))]))
    generator_ref, _ = make_generator(srv_ref.url)
    builder_ref = make_builder(j["registry"], model=v2.MODEL_ROUTE)
    journal_ref = v2._journal_root(tmp_path, "journal-own-row-ref")
    with v2._dispatch(journal_ref, h1[1].plan_bytes, builder_ref, generator_ref,
                      rev_a=j["rev_a"], registry=j["registry"], blocks=j["blocks"],
                      target=t1) as out:
        assert out.status == "REJECTED"
        assert out.accepted is None
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], journal_root=journal_ref)
    assert srv_ref.count("/v1/responses") == 1
    # (c) Stale current policy: the verified COMPLETE evidence with a
    #     current-policy observation that no longer matches the bound
    #     plan refuses before any render evidence.
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], observation=lambda: v2.POLICY_OTHER)
    assert h1[5].count("/v1/responses") == 1
    assert not reached
    # The original, durable context and batch remain readable.
    assert ingestion_store.load(j["store"], w["derived"], w["bundle_id"])
    assert bs.load(w["derived"], w["batch_id"], w["batch_metadata"])
    assert _durable_evidence(h1[2], h1[1].plan_bytes, w["derived"]) == pre
    assert t1.text == original_text


def test_reader_gate_and_boundary_refusals(world, monkeypatch):
    """The current reader gate refuses a scope the supplied grants do
    not cover, and the boundary checks refuse before any store access,
    with no tokenizer start and no new transport."""
    w = world
    j = w["journey"]
    h1 = w["handles"][0]
    reached = _forbidden_session(monkeypatch)
    # The reader gate: a restricted reader whose grants do not cover the
    # record's restrictive effective scope.
    restricted = p.Grants(schema_version=1, corpora=("other",), versions=("1",),
                          labels=("internal",))
    restricted_builder = make_builder(j["registry"], grants=restricted,
                                      model=v2.MODEL_ROUTE)
    assert not p.reader_allows(h1[3].accepted.enriched_scope, restricted, None)
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], grants=restricted, builder=restricted_builder)
    assert not reached
    assert h1[5].count("/v1/responses") == 1
    # Boundary refusals before any store access: a non-Row declaration,
    # a Boolean vector position (the nominal Row carries no parser), a
    # non-Grants reader, a non-callable observation and a non-digest
    # policy are content-free refusals with no store I/O and no worker.
    calls = []

    def forbidden_io(*args, **kwargs):
        calls.append(True)
        raise AssertionError("unexpected store access")

    monkeypatch.setattr(derived_store.Store, "load", forbidden_io)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden_io)
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, object())
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, dataclasses.replace(w["row"], batch_row=True))
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], grants=object())
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], observation="not callable")
    with pytest.raises(esr.EnrichedSourceRowsError):
        _entry(w, w["row"], policy="not a digest")
    assert not calls


def test_entry_spawns_no_worker_and_publishes_nothing(world, monkeypatch):
    """The read-side entry spawns no worker and publishes nothing."""
    w = world
    spawned = []
    published = []

    def forbidden_popen(*args, **kwargs):
        spawned.append(True)
        raise AssertionError("unexpected worker startup")

    def forbidden_publish(*args, **kwargs):
        published.append(True)
        raise AssertionError("unexpected publication")

    monkeypatch.setattr(subprocess, "Popen", forbidden_popen)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden_publish)
    assert _entry(w, w["row"]).bound_row.declaration == w["row"]
    assert not spawned and not published
