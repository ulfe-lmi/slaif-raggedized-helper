"""Bounded ranked original excerpt projection over the normal retained
rerank composition (PAR-013-RANKED-ORIGINAL-PROJECTION-A).

The bounded ordinary ranked-original excerpt handoff
(``private_ranked_originals.project_ranked_originals``) reuses the
reviewed rank-stage selection over the normal caller surface and the
actual retained original excerpt owner, holding one actual enriched
pin, one current authority boundary and one existing absolute end:

- the executed stage changes the top original hit relative to fused
  order: the top-one selected candidate over the executed stage
  scores releases one complete ordered ``OriginalExcerpt`` group for
  the distinct source the fused order would have taken, with the
  exact literal UTF-8 bytes, offsets, fragment order and
  snapshot/catalog/row identity proven by an independent oracle over
  the retained original provenance;
- with a stage cap smaller than the fusion result the selection
  returns only the admitted prefix, so the returned original spans
  carry no unstaged tail and the requested count above the prefix
  returns only that prefix;
- the explicitly authorized RRF-only stage preserves its stage label
  and its fixed reason on the released group with the original
  evidence in fused order;
- a group whose spans exceed the existing citation selector ceiling
  is a typed insufficiency decided before any excerpt exposure, with
  no authority boundary observed and no released partial group, a
  nonempty query with a requested evidence count of zero yields the
  typed bound insufficiency rather than an empty success, and an
  authority that changes before the finished sequence releases is a
  typed refusal with the same held pin intact;
- the distinct empty successful query with no stage propagates the
  distinct empty result with no authority boundary or excerpt
  exposure;
- the entire retained rerank result binds to the held pin and the
  verified catalog before any excerpt exposure: the ranked query
  snapshot, exact pointer generation and pointer bytes and the
  fusion snapshot and catalog identities, so a foreign query
  snapshot or fusion catalog identity carrying otherwise matching
  per-row values refuses at the entry, the exact retained row chunk
  and scope bytes are compared at the row binding, and foreign row
  custody - the same hit identity bound to another retained row -
  refuses content-free at the binding helper, which exposes the
  native span selectors in original fragment order;
- the trusted authority callback receives the explicit bounded
  source identity on every nested call and selects the current state
  by that identity: a valid two-source group within the ceiling (the
  bounded lower-span two-source witness) proves the exact received
  identity at every stage, and an observation belonging to the other
  authorized document at one specifically targeted stage refuses the
  exposure with no released partial group.

The fixtures build the actual retained rerank result and original store.
Short list items occupy the former blank positions in the long and
short group controls. The ordinary prose witness uses the original
documents byte for byte. All reuse the shared native resident encoder
session, the bound enriched builder helpers, the pinned native
fixture and the fixed trusted transport setup unchanged from the
reviewed projection, pair request and normal composition suites,
with the cached synthetic CPU fixture and the short local AF_UNIX
scratch; the actual pin and encoder are closed on every exit path
of each focused test.  All synthetic and offline: no
representative measurement, deployed service, GPU, precision or
installed-service qualification is established.  Bounded pytest in
owned scratch: wall 220s, CPU 150s, address space 1 GiB, one
thread.  Baseline NOT_RUN. DHA NONE.
"""
from dataclasses import replace
import hashlib
import json
import sys
import time
from pathlib import Path

import contextlib
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from dataclasses import asdict

from test_native_tokenizers import make_native  # noqa: E402
import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _complete,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DEFINITION_FINGERPRINT,
    DOC_A as ORDINARY_A,
    DOC_C as ORDINARY_C,
    EXECUTION_FINGERPRINT,
    SPACE_ID,
)
import test_rerank_candidate_projection as projection_test  # noqa: E402
import test_rerank_normal_composition as composition_test  # noqa: E402
import test_rerank_pair_request as pair_test  # noqa: E402

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry as cr,
)
from slaif_raggedized_helper import (  # noqa: E402
    config,
)
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_vectors,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_retrieval as er,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_source_rows as esr,
)
from slaif_raggedized_helper import (  # noqa: E402
    ingestion_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers as nt,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_ranked_originals as projo,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_rows as rrs,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)
from slaif_raggedized_helper import (  # noqa: E402
    retrieval_representation as rr,
)
from slaif_raggedized_helper import (  # noqa: E402
    schema,
)
from slaif_raggedized_helper import (  # noqa: E402
    source_evidence as se,
)
from slaif_raggedized_helper import (  # noqa: E402
    vector_codec,
)
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    OriginalStore,
    parse_manifest,
)

DOC = pair_test.DOC
DEADLINE_MS = 60000
END_LEASE = 60.0

# Keep each original paragraph and search term, with one literal list
# record in each former standalone blank position.
DOC_A = ORDINARY_A.replace("\n\n", "\n- item\n")
DOC_C = ORDINARY_C.replace("\n\n", "\n- note\n")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def canonical_map(header, rows, kind=rrs._ENRICHED_KIND):
    obj = dict(schema=1, kind=kind, **header,
               rows=[asdict(row) for row in rows])
    return json.dumps(obj, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":")).encode("ascii")


def _store_two_titled(tmp_path, doc_a, doc_c):
    """Two documents with the same corpus/version/labels partition key
    and different exact document/revision scopes."""
    root = tmp_path / "root"
    root.mkdir()
    raw_a = doc_a.encode("utf-8")
    raw_c = doc_c.encode("utf-8")
    (root / "a").write_bytes(raw_a)
    (root / "c").write_bytes(raw_c)

    def source(name, raw, title):
        return dict(
            logical_id=name,
            relative_path=name,
            display_uri=f"urn:owned-{name}",
            corpus="ctx",
            access_labels=["internal"],
            processing_approved=True,
            redistribution_rights="allowed",
            media_type="text/markdown",
            version="1",
            size=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
            title=title,
        )

    sources = parse_manifest(
        json.dumps(
            dict(schema_version=1,
                 sources=[source("a", raw_a, "Alpha Original"),
                          source("c", raw_c, "Sigma Original")])
        ).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    return store, [store.admit(root, s) for s in sources]


def _titled_dual_world(tmp_path, server, doc_a=DOC_A, doc_c=DOC_C):
    """The retained dual world with independently titled originals."""
    paths, runtime, make = make_native(tmp_path)
    store, (rev_a, rev_c) = _store_two_titled(tmp_path, doc_a, doc_c)
    derived_root = v2._store_root(tmp_path, "derived")
    derived = derived_store.Store(derived_root)
    try:
        defs = (make(paths[0], "bge_body"), make(paths[0], "bge_representation"),
                make(paths[1], "reranker_pair"))
        metadata_a, members_a, item_a, result_a = make_bundle(
            store, rev_a, defs, runtime)
        metadata_c, members_c, item_c, result_c = make_bundle(
            store, rev_c, defs, runtime)
        assert len(result_a.chunks) >= 1 and len(result_c.chunks) >= 1
        journeys = {
            "a": dict(store=store, rev_a=rev_a,
                      registry=p.Registry((rev_a,), (item_a.dependency,),
                                          item_a.blocks),
                      blocks=item_a.blocks,
                      extraction_id=item_a.dependency.extraction_id),
            "c": dict(store=store, rev_a=rev_c,
                      registry=p.Registry((rev_c,), (item_c.dependency,),
                                          item_c.blocks),
                      blocks=item_c.blocks,
                      extraction_id=item_c.dependency.extraction_id),
        }
        t_a, t_c = result_a.chunks[0], result_c.chunks[0]
        assert t_a.policy_id == t_c.policy_id
        h_a = _complete(journeys["a"], t_a, tmp_path, "dual-a", derived, server)
        h_c = _complete(journeys["c"], t_c, tmp_path, "dual-c", derived, server)
        assert h_a[3].status == "RUNNING" and h_c[3].status == "RUNNING"
        assert h_a[5].count("/v1/responses") == 1
        assert h_c[5].count("/v1/responses") == 1
        bundle_a_id = ingestion_store.publish(store, derived,
                                              metadata_a, members_a)
        bundle_c_id = ingestion_store.publish(store, derived,
                                              metadata_c, members_c)
        bundle_a = ingestion_store.load(store, derived, bundle_a_id)
        bundle_c = ingestion_store.load(store, derived, bundle_c_id)
        # The same partition key (corpus/version/labels) over two
        # different exact document/revision scopes.
        scope_a = bundle_a.scope.model_dump(mode="json")
        scope_c = bundle_c.scope.model_dump(mode="json")
        assert scope_a != scope_c
        assert (scope_c["corpus"], scope_c["version"], scope_c["labels"]) == \
            (scope_a["corpus"], scope_a["version"], scope_a["labels"])
        partition = schema.fingerprint(dict(
            schema=1, corpus=scope_a["corpus"], version=scope_a["version"],
            labels=scope_a["labels"]))
        # The stored-row values from the actual live owner render
        # (synthetic setup; the entry under test starts no worker).
        entries = []
        for handle, target, j, bundle, bundle_id in (
            (h_a, t_a, journeys["a"], bundle_a, bundle_a_id),
            (h_c, t_c, journeys["c"], bundle_c, bundle_c_id)):
            rep = er._owned_enriched_render(
                handle[2], handle[1].plan_bytes, handle[0],
                original=j["rev_a"], registry=j["registry"],
                approved_blocks=j["blocks"], target=target,
                grants=GRANTS_OK, restrictions=None,
                template_id=TEMPLATE_ID, policy=v2.POLICY,
                store=derived, definition=defs[1], native_runtime=runtime)
            assert rep.count == nt.count(defs[1], runtime, rep.text)
            entries.append(dict(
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
                bundle_container_id=bundle_id,
                bundle_metadata_sha256=digest(bundle.metadata_json)))
        # The actual shared row-map ordering over the one partition.
        entries.sort(key=lambda r: (r["chunk_id"], r["representation_id"]))
        r0, r1 = entries
        # Distinct stored vectors; the reversed stored layout keeps the
        # batch positions independent of the wire order (batch row 0
        # holds the wire row at position 1).
        vectors = []
        for i in range(2):
            vector = np.zeros(1024, dtype="<f4")
            vector[i] = 1.0
            vectors.append(vector)
        matrix = np.stack([vectors[1], vectors[0]])
        enc = vector_codec.encode(matrix, bs.POLICY)
        header = dict(
            space_id=SPACE_ID,
            definition_fingerprint=DEFINITION_FINGERPRINT,
            representation_policy_fingerprint=schema.fingerprint(dict(
                kind=esr.ENRICHED_POLICY_KIND,
                enriched_policy=asdict(rr.EnrichedPolicy()),
                batch_policy=asdict(rr.BatchPolicy())))[7:],
            chunk_policy_fingerprint=t_a.policy_id.removeprefix("sha256:"),
            normalization_policy_id=embedding_vectors.POLICY_ID,
        )
        def stored_row(entry):
            # The stored batch row carries exactly the eight common
            # fields; the list position is the stored batch position.
            return {k: entry[k] for k in (
                "chunk_id", "revision_id", "extraction_id",
                "representation_id", "rendered_sha256",
                "source_scope_sha256", "input_sha256", "token_count")}
        batch_obj = dict(
            schema=1, kind="embedding-batch-v1",
            dependencies=dict(
                space_id=SPACE_ID, inventory_id="b" * 64,
                definition_fingerprint="c" * 64,
                execution_fingerprint=EXECUTION_FINGERPRINT,
                tokenizer_sha256=defs[1].sha256,
                representation_policy_fingerprint=header[
                    "representation_policy_fingerprint"],
                normalization_policy_id=embedding_vectors.POLICY_ID),
            rows=[stored_row(r1), stored_row(r0)],
            vector_container_sha256=enc.container_sha256,
            vector_payload_sha256=enc.payload_sha256,
            codec_policy_fingerprint=bs.POLICY.fingerprint())
        batch_metadata = wire(batch_obj)
        batch_id = bs.publish(derived, batch_metadata, enc.container)
        wire_rows = [
            rrs.Row(ordinal=0, partition_id=partition, partition_row=0,
                    chunk_id=r0["chunk_id"], revision_id=r0["revision_id"],
                    extraction_id=r0["extraction_id"],
                    representation_id=r0["representation_id"],
                    rendered_sha256=r0["rendered_sha256"],
                    source_scope_sha256=r0["source_scope_sha256"],
                    input_sha256=r0["input_sha256"],
                    token_count=r0["token_count"],
                    bundle_container_id=r0["bundle_container_id"],
                    bundle_metadata_sha256=r0["bundle_metadata_sha256"],
                    batch_container_id=batch_id,
                    batch_metadata_sha256=digest(batch_metadata),
                    batch_row=1,
                    execution_fingerprint=EXECUTION_FINGERPRINT),
            rrs.Row(ordinal=1, partition_id=partition, partition_row=1,
                    chunk_id=r1["chunk_id"], revision_id=r1["revision_id"],
                    extraction_id=r1["extraction_id"],
                    representation_id=r1["representation_id"],
                    rendered_sha256=r1["rendered_sha256"],
                    source_scope_sha256=r1["source_scope_sha256"],
                    input_sha256=r1["input_sha256"],
                    token_count=r1["token_count"],
                    bundle_container_id=r1["bundle_container_id"],
                    bundle_metadata_sha256=r1["bundle_metadata_sha256"],
                    batch_container_id=batch_id,
                    batch_metadata_sha256=digest(batch_metadata),
                    batch_row=0,
                    execution_fingerprint=EXECUTION_FINGERPRINT),
        ]
        map_bytes = canonical_map(header, wire_rows)
        yield dict(
            store=store, derived=derived,
            derived_root=derived_root, store_root=store.root,
            journeys=journeys, targets=dict(a=t_a, c=t_c),
            handles=dict(a=h_a, c=h_c),
            bundles=dict(a=bundle_a, c=bundle_c),
            partition=partition,
            matrix=matrix, vectors=vectors,
            batch_id=batch_id, batch_metadata=batch_metadata,
            wire_rows=wire_rows, header=header, map_bytes=map_bytes,
            defs=defs, runtime=runtime)
    finally:
        derived.close()
        store.close()


@pytest.fixture
def titled_dual(tmp_path, server):
    yield from _titled_dual_world(tmp_path, server)


# The bounded lower-span two-source witness: the same titled dual
# world over two shorter original documents, so each retained row
# projects fewer native spans and a complete two-source group stays
# under the existing citation selector ceiling.
SHORT_A = ("# Heading\n\n"
           + "\n\n".join("hello world. " * 30 for _ in range(2)) + "\n")
SHORT_C = ("# Section\n\n"
           + "\n\n".join("second document. " * 30 for _ in range(2))
           + "\n")


@pytest.fixture
def short_titled_dual(tmp_path, server):
    yield from _titled_dual_world(
        tmp_path, server,
        SHORT_A.replace("\n\n", "\n- note\n"), SHORT_C.replace("\n\n", "\n- note\n"),
    )


@pytest.fixture
def ordinary_titled_dual(tmp_path, server):
    yield from _titled_dual_world(tmp_path, server, ORDINARY_A, ORDINARY_C)


def _retained_close(setup):
    owner, encoder = setup[6], setup[2]
    if owner.state != "CLOSED":
        owner.close()
    encoder.close()


@pytest.fixture
def retained(titled_dual, tmp_path, monkeypatch):
    """The genuine final retained enriched publication under its
    generation-1 selection, held by an actual active pin, over the
    titled dual world; the actual pin and encoder are closed on
    every exit path."""
    setup = projection_test._setup(titled_dual, tmp_path, monkeypatch)
    try:
        yield setup
    finally:
        _retained_close(setup)


@pytest.fixture
def short_retained(short_titled_dual, tmp_path, monkeypatch):
    """The same held generation-1 publication over the bounded
    lower-span two-source witness."""
    setup = projection_test._setup(short_titled_dual, tmp_path, monkeypatch)
    try:
        yield setup
    finally:
        _retained_close(setup)


@pytest.fixture
def ordinary_retained(ordinary_titled_dual, tmp_path, monkeypatch):
    setup = projection_test._setup(ordinary_titled_dual, tmp_path, monkeypatch)
    try:
        yield setup
    finally:
        _retained_close(setup)


def _excerpt_authority(bound_row, grants=GRANTS_OK, restrictions=None):
    """The per-document current admission for one held bound row:
    the exact revision and the bound source-scope digest."""
    scope = p.admit_record("Scope", bound_row.scope_bytes)
    return se.ExcerptAuthority(
        grants, restrictions, scope.document_id, scope.revision_id,
        hashlib.sha256(bound_row.scope_bytes).hexdigest())


def _excerpt_provider(states, override=None):
    """The trusted owner callback: the current state is selected by
    the explicit source identity the projection supplies on every
    call, and the exact received boundary and identity are logged;
    an optional per-identity call-index override stands in for one
    specifically targeted stage."""
    calls = []
    counts = {}

    def provider(boundary, admission, source_identity):
        index = counts.get(source_identity, 0)
        counts[source_identity] = index + 1
        calls.append((boundary, source_identity))
        if override is not None and (source_identity, index) in override:
            return override[(source_identity, index)]
        return states[source_identity]

    provider.calls = calls
    return provider


@contextlib.contextmanager
def _transport(retained, tmp_path, policy=None, collaborator_flags=None):
    """The pinned native definition and the fixed trusted transport
    setup over the exact private socket, closed on every exit path."""
    (d, root, encoder, identity, final1, first, owner, held, reached) = \
        retained
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = composition_test._transport_setup(
        tmp_path, definition, runtime, policy=policy,
        collaborator_flags=collaborator_flags)
    try:
        yield (d, root, encoder, identity, final1, first, owner, held,
               reached, collaborator, transport, client, composition)
    finally:
        client.close()
        transport.close()


def _assert_oracle(d, hit, group, doc_key):
    """The independent literal-byte, offset, identity and
    fragment-order oracle over the exact retained original
    provenance of the bound journey: every released excerpt is the
    exact native block text slice, and the group order is the
    bound chunk's original fragment order."""
    journey = d["journeys"][doc_key]
    chunk = p.admit_record("Chunk", hit.original_chunk_bytes)
    spans = [f for f in chunk.fragments if type(f) is p.SourceFragment]
    assert len(spans) == len(group)
    blocks_by_id = {b.block_id: b for b in journey["blocks"]}
    for fragment, excerpt in zip(spans, group):
        block = blocks_by_id[fragment.block_id]
        assert block.origin == "native" and block.kind != "visual"
        assert excerpt.block_id == fragment.block_id
        assert (excerpt.start, excerpt.end) == (fragment.start, fragment.end)
        assert excerpt.excerpt_bytes == block.text[
            fragment.start:fragment.end].encode("utf-8")
        assert excerpt.block_chars == len(block.text)
        assert excerpt.block_text_sha256 == hashlib.sha256(
            block.text.encode("utf-8")).hexdigest()
        assert excerpt.revision_id == journey["rev_a"].revision_id
        assert excerpt.chunk_id == hit.chunk_id
        assert excerpt.representation_id == hit.representation_id
        assert excerpt.scope_sha256 == hashlib.sha256(
            hit.scope_bytes).hexdigest()


def test_executed_stage_reverses_the_top_original_hit(retained, tmp_path):
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        stage = result.stage
        assert type(stage) is ordering.OrderedRerankResult
        assert stage.kind == ordering.KIND_RERANKED
        kernel_hits = result.query.hybrid.fusion.hits
        # The controlled two-row tie: fused rank one is the
        # ordinal-0 hit, and the executed stage scores fully
        # reverse that fused order.
        assert [(hit.ordinal, hit.rank) for hit in kernel_hits] == [
            (0, 1), (1, 2)]
        assert [(row.hit.ordinal, row.rerank_score)
                for row in stage.hits] == [(1, 0.5), (0, 0.25)]
        held_rows = projection_test._held_by_ordinal(held)
        # One current authority state for the one selected source,
        # selected by the explicit source identity on every call.
        auth_c = _excerpt_authority(held_rows[1])
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        ep = _excerpt_provider({key_c: auth_c})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        # The released group preserves the stage label and the
        # original selected hit: the distinct top evidence the
        # fused order would have taken.
        assert type(projected) is projo.RankedOriginalGroup
        assert (projected.kind, projected.stage_kind,
                projected.reason) == (
            projo.KIND_GROUP, ordering.KIND_RERANKED, None)
        assert len(projected.hits) == 1
        assert projected.hits[0] is stage.hits[0].hit
        assert projected.hits[0] is kernel_hits[1]
        assert projected.hits[0] is not kernel_hits[0]
        # One complete ordered excerpt group for the selected
        # hit: the literal original text of the reversed top
        # document, in original fragment order.
        assert len(projected.groups) == 1
        group = projected.groups[0]
        hit = projected.hits[0]
        _assert_oracle(d, hit, group, "c")
        assert all(e.document_id == "c" for e in group)
        assert all(e.title == "Sigma Original" for e in group)
        assert all(e.snapshot_id == final1 for e in group)
        source = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root),
            deadline_ms=DEADLINE_MS)
        assert all(e.catalog_id == source.catalog_id for e in group)
        bound_scope = p.admit_record("Scope", held_rows[1].scope_bytes)
        assert all(e.scope == bound_scope for e in group)
        assert all(
            e.representation_id
            == held_rows[1].declaration.representation_id for e in group)
        assert all(
            e.source_sha256 == hashlib.sha256(DOC_C.encode()).hexdigest()
            for e in group)
        # The exact keys received at every stage under the same end:
        # the baseline read observation, the seam's three
        # observations per excerpt, and the release observation,
        # each for the one bound source identity.
        assert ep.calls == (
            [("before_read", key_c)]
            + [("before_read", key_c), ("before_read", key_c),
               ("before_return", key_c)] * 12
            + [("before_return", key_c)])
        # The held pin and the untouched ordinary fusion stay
        # intact.
        assert owner.check() == held
        assert len(kernel_hits) == 2
        assert all(h.score == 1.0 / 61 for h in kernel_hits)
        assert not reached


def test_stage_cap_smaller_than_the_fusion_exposes_no_unstaged_tail(retained, tmp_path):  # noqa: B950
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=1, composition=composition)
        stage = result.stage
        assert type(stage) is ordering.OrderedRerankResult
        kernel_hits = result.query.hybrid.fusion.hits
        # The full fusion still carries both tied rows; the
        # admitted stage prefix is exactly the first fused hit.
        assert [(hit.ordinal, hit.rank) for hit in kernel_hits] == [
            (0, 1), (1, 2)]
        assert len(stage.hits) == 1
        assert stage.hits[0].hit is kernel_hits[0]
        held_rows = projection_test._held_by_ordinal(held)
        # One current authority state for the one selected source,
        # selected by the explicit source identity on every call.
        auth_a = _excerpt_authority(held_rows[0])
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider({key_a: auth_a})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE)
        # The requested count above the admitted prefix returns
        # only that prefix: no unstaged tail in the returned
        # original spans.
        assert type(projected) is projo.RankedOriginalGroup
        assert (projected.stage_kind, projected.reason) == (
            ordering.KIND_RERANKED, None)
        assert len(projected.hits) == 1
        assert projected.hits[0] is kernel_hits[0]
        assert len(projected.groups) == 1
        group = projected.groups[0]
        _assert_oracle(d, kernel_hits[0], group, "a")
        assert all(e.document_id == "a" for e in group)
        assert all(e.title == "Alpha Original" for e in group)
        assert all(e.document_id != "c" for e in group)
        # The exact keys received at every stage: the baseline
        # observation, the seam's three observations per excerpt and
        # the release observation for the one bound source identity.
        assert ep.calls == (
            [("before_read", key_a)]
            + [("before_read", key_a), ("before_read", key_a),
               ("before_return", key_a)] * 12
            + [("before_return", key_a)])
        assert owner.check() == held
        assert not reached


def test_empty_query_propagates_the_distinct_empty_result(retained, tmp_path):  # noqa: B950
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        # The genuinely empty retained result: the current
        # authorization restricts every row of the held snapshot.
        restrictions = p.Restrictions(schema_version=1, corpora=(),
                                      versions=())
        provider = projection_test._provider(
            [projection_test._authority(restrictions=restrictions)])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        assert result.stage is None
        assert result.query.hybrid.fusion.hits == ()
        ep = _excerpt_provider({})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        # The distinct empty result: not a group, a refusal or an
        # insufficiency, with no authority boundary or excerpt
        # exposure.
        assert type(projected) is projo.RankedOriginalEmpty
        assert projected.kind == projo.KIND_EMPTY
        assert type(projected) is not projo.RankedOriginalGroup
        assert type(projected) is not projo.RankedOriginalRefused
        assert type(projected) is not projo.RankedOriginalInsufficient
        assert ep.calls == []
        assert owner.check() == held
        assert not reached


def test_authorized_rrf_only_stage_preserves_label_reason_and_spans(retained, tmp_path):  # noqa: B950
    policy = config.DegradationPolicy(
        enabled=True, allow=[config.DegradationStep(name="rrf-only")])
    with _transport(retained, tmp_path, policy=policy,
                    collaborator_flags={"worker_crash": True}) as (
        d, root, encoder, identity, final1, first, owner, held,
        reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        stage = result.stage
        assert type(stage) is ordering.RrfOnlyResult
        assert stage.kind == ordering.KIND_RRF_ONLY
        assert stage.reason == "reranker unavailable"
        kernel_hits = result.query.hybrid.fusion.hits
        # The explicitly authorized RRF-only output retains its
        # fused order with the original evidence preserved.
        assert len(kernel_hits) == 2
        assert stage.hits == kernel_hits
        for stage_hit, hit in zip(stage.hits, kernel_hits):
            assert stage_hit is hit
        held_rows = projection_test._held_by_ordinal(held)
        # One current authority state for the one selected source,
        # selected by the explicit source identity on every call.
        auth_a = _excerpt_authority(held_rows[0])
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider({key_a: auth_a})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        # The stage label and the explicit authorized RRF-only
        # reason are preserved on the released group, and the
        # RRF-only selection retains the fused order: the top
        # selected original is the fused rank-one hit.
        assert type(projected) is projo.RankedOriginalGroup
        assert projected.kind == projo.KIND_GROUP
        assert (projected.stage_kind, projected.reason) == (
            ordering.KIND_RRF_ONLY, "reranker unavailable")
        assert len(projected.hits) == 1
        assert projected.hits[0] is kernel_hits[0]
        assert len(projected.groups) == 1
        _assert_oracle(d, kernel_hits[0], projected.groups[0], "a")
        assert all(e.document_id == "a" for e in projected.groups[0])
        # The exact keys received at every stage: the baseline
        # observation, the seam's three observations per excerpt and
        # the release observation for the one bound source identity.
        assert ep.calls == (
            [("before_read", key_a)]
            + [("before_read", key_a), ("before_read", key_a),
               ("before_return", key_a)] * 12
            + [("before_return", key_a)])
        assert owner.check() == held
        assert not reached


def test_group_above_the_citation_ceiling_is_a_typed_insufficiency(retained, tmp_path):  # noqa: B950
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        kernel_hits = result.query.hybrid.fusion.hits
        assert len(kernel_hits) == 2
        for hit in kernel_hits:
            chunk = p.admit_record("Chunk", hit.original_chunk_bytes)
            assert len(chunk.fragments) == 12
            assert all(type(f) is p.SourceFragment and f.copied_text.strip()
                       for f in chunk.fragments)
        ep = _excerpt_provider({})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE)
        # Both complete selected hits project twelve spans each:
        # the group above the existing citation selector ceiling
        # is a typed insufficiency, decided before any excerpt
        # exposure - no authority boundary is observed and no
        # partial group is released.
        assert 12 * 2 > cr.MAX_SELECTORS
        assert type(projected) is projo.RankedOriginalInsufficient
        assert projected.kind == projo.KIND_INSUFFICIENT
        assert projected.reason == projo.INSUFF_CEILING
        assert ep.calls == []
        assert owner.check() == held
        assert not reached


def test_ordinary_blank_layout_keeps_exact_storage_but_releases_six_spans_per_hit(
    ordinary_retained, tmp_path,
):
    with _transport(ordinary_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider([projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition,
        )
        held_rows = projection_test._held_by_ordinal(held)
        expected_hits = tuple(row.hit for row in result.stage.hits)
        assert tuple(hit.ordinal for hit in expected_hits) == (1, 0)
        keys = []
        states = {}
        for hit in expected_hits:
            auth = _excerpt_authority(held_rows[hit.ordinal])
            key = (auth.document_id, auth.revision_id, auth.scope_sha256)
            keys.append(key)
            states[key] = auth
        assert tuple(key[0] for key in keys) == ("c", "a")
        ep = _excerpt_provider(states)
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE,
        )
        assert type(projected) is projo.RankedOriginalGroup
        assert projected.stage_kind == ordering.KIND_RERANKED and projected.reason is None
        assert len(projected.hits) == len(projected.groups) == 2
        assert tuple(map(len, projected.groups)) == (6, 6)
        assert sum(map(len, projected.groups)) <= cr.MAX_SELECTORS == 16

        for hit, expected_hit, group, name, original in zip(
            projected.hits, expected_hits, projected.groups, ("c", "a"), (ORDINARY_C, ORDINARY_A),
            strict=True,
        ):
            assert hit is expected_hit
            journey = d["journeys"][name]
            assert d["store"].read_original(hit.revision_id) == original.encode("utf-8")
            chunk = p.admit_record("Chunk", hit.original_chunk_bytes)
            assert chunk == d["targets"][name]
            lines = original.splitlines(keepends=True)[:12]
            blocks = journey["blocks"][:12]
            assert len(chunk.fragments) == len(lines) == len(blocks) == 12
            assert chunk.text == "".join(lines)
            assert lines[1::2] == ["\n"] * 6
            for index, (fragment, block, literal) in enumerate(
                zip(chunk.fragments, blocks, lines, strict=True),
            ):
                assert type(fragment) is p.SourceFragment
                assert (block.order, block.origin, block.text) == (index, "native", literal)
                assert block.anchor == f"section:1/line:{index + 1}"
                assert (fragment.block_id, fragment.start, fragment.end, fragment.copied_text) == (
                    block.block_id, 0, len(literal), literal,
                )
            for excerpt, block, literal in zip(group, blocks[::2], lines[::2], strict=True):
                assert (excerpt.block_id, excerpt.start, excerpt.end, excerpt.anchor) == (
                    block.block_id, 0, len(literal), block.anchor,
                )
                assert excerpt.excerpt_bytes == literal.encode("utf-8")
                assert excerpt.chunk_id == hit.chunk_id and excerpt.revision_id == hit.revision_id
                assert excerpt.snapshot_id == final1 and excerpt.document_id == name

        expected_calls = []
        for key in keys:
            expected_calls.append(("before_read", key))
            expected_calls.extend(
                [("before_read", key), ("before_read", key), ("before_return", key)] * 6
            )
        expected_calls.extend(("before_return", key) for key in keys)
        assert ep.calls == expected_calls
        assert owner.check() == held
        assert not reached


def test_authority_change_before_release_refuses_the_sequence(retained, tmp_path):  # noqa: B950
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        stage = result.stage
        assert stage.hits[0].hit.ordinal == 1
        held_rows = projection_test._held_by_ordinal(held)
        top = held_rows[1]
        # The finished sequence's release observation for the
        # source is the changed current authority: the reader
        # allowance now denies every corpus.  The state map is
        # otherwise unchanged; only the specifically targeted
        # release stage (the 37th per-identity call) supplies the
        # changed state.
        auth = _excerpt_authority(top)
        key = (auth.document_id, auth.revision_id, auth.scope_sha256)
        changed = _excerpt_authority(
            top,
            restrictions=p.Restrictions(
                schema_version=1, corpora=(), versions=()))
        ep = _excerpt_provider({key: auth},
                               override={(key, 37): changed})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        assert type(projected) is projo.RankedOriginalRefused
        assert projected.kind == projo.KIND_REFUSED
        assert projected.reason == projo.REASON_RELEASE
        # The finished sequence reaches the release boundary: the
        # baseline read, the seam's three observations per
        # excerpt, and the changed final source observation - each
        # logged with the one bound source identity.
        assert ep.calls == (
            [("before_read", key)]
            + [("before_read", key), ("before_read", key),
               ("before_return", key)] * 12
            + [("before_return", key)])
        # The same held pin stays intact: no group is released.
        assert owner.check() == held
        assert not reached


def test_foreign_row_custody_refuses_the_binding(retained, tmp_path):
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        source = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root),
            deadline_ms=DEADLINE_MS)
        # Same snapshot and catalog: the bound hit binds its own
        # catalog row under the held pin.
        assert source.snapshot_id == final1
        kernel_hits = result.query.hybrid.fusion.hits
        hit = kernel_hits[0]
        scope, scope_sha256 = projo._bind_hit(hit, source)
        assert scope_sha256 == hashlib.sha256(hit.scope_bytes).hexdigest()
        row = source.rows[hit.ordinal]
        assert p.admit_record("Scope", row.scope_bytes) == scope
        assert row.scope_bytes == hit.scope_bytes
        # Foreign row custody: the same hit identity bound to
        # another retained row refuses content-free.
        for forged in (
                replace(hit,
                        representation_id=kernel_hits[1].representation_id),
                replace(hit, ordinal=1),
                replace(hit, revision_id=kernel_hits[1].revision_id),
                replace(hit,
                        scope_bytes=kernel_hits[1].scope_bytes)):
            with pytest.raises(ValueError):
                projo._bind_hit(forged, source)
        # The exact retained row chunk bytes: a byte-retyped copy of
        # the same logical chunk (identical admitted fields, other
        # row values matching) bound to the retained row refuses.
        chunk_dict = json.loads(hit.original_chunk_bytes)
        retyped = json.dumps(
            dict(reversed(list(chunk_dict.items()))),
            sort_keys=False, separators=(",", ":")).encode("utf-8")
        retyped_hit = replace(hit, original_chunk_bytes=retyped)
        with pytest.raises(ValueError):
            projo._bind_hit(retyped_hit, source)
        # The same bound chunk exposes its native span selectors
        # in original fragment order.
        chunk = p.admit_record("Chunk", hit.original_chunk_bytes)
        blocks_by_id = {}
        for raw_block in source.blocks:
            block = p.admit_record("Block", raw_block)
            blocks_by_id.setdefault(block.block_id, block)
        spans = projo._native_spans(chunk, blocks_by_id)
        fragments = [f for f in chunk.fragments
                     if type(f) is p.SourceFragment]
        assert spans == tuple((f.block_id, f.start, f.end)
                              for f in fragments)
        assert len(spans) == 12
        # The entire retained rerank result binds to the held pin
        # and the verified catalog before any excerpt exposure: a
        # foreign query snapshot identity or a foreign fusion
        # catalog identity - carrying otherwise matching per-row
        # values - refuses at the entry.
        foreign_query = replace(
            result.query,
            snapshot_id="0" * 64,
            generation=2,
            pointer_bytes=(bytes([result.query.pointer_bytes[0] ^ 1])
                           + result.query.pointer_bytes[1:]))
        ep = _excerpt_provider({})
        projected = projo.project_ranked_originals(
            replace(result, query=foreign_query),
            d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        assert type(projected) is projo.RankedOriginalRefused
        assert projected.reason == projo.REASON_BINDING
        foreign_fusion = replace(result.query.hybrid.fusion,
                                 catalog_id="1" * 64)
        foreign_query2 = replace(result.query,
                                 hybrid=replace(
                                     result.query.hybrid,
                                     fusion=foreign_fusion))
        projected2 = projo.project_ranked_originals(
            replace(result, query=foreign_query2),
            d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        assert type(projected2) is projo.RankedOriginalRefused
        assert projected2.reason == projo.REASON_BINDING
        assert ep.calls == []
        assert not reached


def test_zero_requested_evidence_over_nonempty_stage_is_insufficient(retained, tmp_path):  # noqa: B950
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        # The genuinely nonempty query: the fused stage admits both
        # tied rows.
        assert len(result.query.hybrid.fusion.hits) == 2
        ep = _excerpt_provider({})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=0, end=time.monotonic() + END_LEASE)
        # A nonempty query with a requested evidence count of zero
        # has no admissible group: a typed insufficiency rather
        # than an empty success, with no authority boundary or
        # excerpt exposure.
        assert type(projected) is projo.RankedOriginalInsufficient
        assert projected.kind == projo.KIND_INSUFFICIENT
        assert projected.reason == projo.INSUFF_BOUND
        assert ep.calls == []
        assert owner.check() == held
        assert not reached


def test_two_source_group_binds_the_callback_to_each_source(short_retained, tmp_path):  # noqa: B950
    with _transport(short_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        stage = result.stage
        assert type(stage) is ordering.OrderedRerankResult
        kernel_hits = result.query.hybrid.fusion.hits
        assert [(hit.ordinal, hit.rank) for hit in kernel_hits] == [
            (0, 1), (1, 2)]
        assert [(row.hit.ordinal, row.rerank_score)
                for row in stage.hits] == [(1, 0.5), (0, 0.25)]
        held_rows = projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        auth_a = _excerpt_authority(held_rows[0])
        # The bounded lower-span witness: each retained row
        # projects its native source fragments, counted
        # independently over the bound chunks; the complete
        # two-source group stays under the existing citation
        # selector ceiling.
        spans_c = [f for f in
                   p.admit_record("Chunk", kernel_hits[1].original_chunk_bytes)
                   .fragments if type(f) is p.SourceFragment]
        spans_a = [f for f in
                   p.admit_record("Chunk", kernel_hits[0].original_chunk_bytes)
                   .fragments if type(f) is p.SourceFragment]
        assert len(spans_c) == len(spans_a) < 12
        assert len(spans_c) == len(spans_a) == 5
        assert all(fragment.copied_text.strip() for fragment in (*spans_c, *spans_a))
        assert 2 * len(spans_c) <= cr.MAX_SELECTORS
        n = len(spans_c)
        # The trusted authority collaborator: the per-source state
        # map is selected by the explicit source identity on every
        # call (the stage order selects the ordinal-1 source first
        # and the ordinal-0 source second), with the release
        # observations for each source last.
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider({key_c: auth_c, key_a: auth_a})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE)
        assert type(projected) is projo.RankedOriginalGroup
        assert (projected.kind, projected.stage_kind,
                projected.reason) == (
            projo.KIND_GROUP, ordering.KIND_RERANKED, None)
        assert len(projected.hits) == 2
        assert projected.hits[0] is kernel_hits[1]
        assert projected.hits[1] is kernel_hits[0]
        # Two complete ordered excerpt groups, one per bound
        # source, each in original fragment order.
        assert len(projected.groups) == 2
        _assert_oracle(d, kernel_hits[1], projected.groups[0], "c")
        _assert_oracle(d, kernel_hits[0], projected.groups[1], "a")
        assert all(e.document_id == "c" for e in projected.groups[0])
        assert all(e.document_id == "a" for e in projected.groups[1])
        assert all(e.title == "Sigma Original"
                   for e in projected.groups[0])
        assert all(e.title == "Alpha Original"
                   for e in projected.groups[1])
        assert all(e.snapshot_id == final1 for e in
                   projected.groups[0] + projected.groups[1])
        # The exact keys received at every stage: without implicit
        # call-order state, the callback is bound to the current
        # source identity on every nested call, and every actual
        # excerpt observation is logged with that identity.

        def tri(key):
            return [("before_read", key), ("before_read", key),
                    ("before_return", key)]

        expected = ([("before_read", key_c)]
                    + [entry for _ in range(n) for entry in tri(key_c)]
                    + [("before_read", key_a)]
                    + [entry for _ in range(n) for entry in tri(key_a)]
                    + [("before_return", key_c), ("before_return", key_a)])
        assert ep.calls == expected
        assert len(ep.calls) == 2 * (1 + 3 * n) + 2
        assert owner.check() == held
        assert not reached


def test_wrong_source_observation_refuses_exposure(short_retained, tmp_path):  # noqa: B950
    with _transport(short_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        kernel_hits = result.query.hybrid.fusion.hits
        held_rows = projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        auth_a = _excerpt_authority(held_rows[0])
        n = len([f for f in
                 p.admit_record("Chunk",
                                kernel_hits[1].original_chunk_bytes)
                 .fragments if type(f) is p.SourceFragment])
        # The ordinal-1 source has at least one native span, so its
        # second per-identity call is the first excerpt
        # observation, not the release.
        assert n >= 1
        # The first nested observation of the ordinal-1 source's
        # first excerpt (its second per-identity call) is for the
        # other authorized document: the state map otherwise
        # supplies each source its own state, and only that
        # specifically targeted stage receives the other source.
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider(
            {key_c: auth_c, key_a: auth_a},
            override={(key_c, 1): auth_a})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE)
        assert type(projected) is projo.RankedOriginalRefused
        assert projected.kind == projo.KIND_REFUSED
        assert projected.reason == projo.REASON_EXPOSURE
        # The sequence ends at the failed nested observation: the
        # baseline for the ordinal-1 source and that source's
        # first excerpt observation, both logged with its identity.
        assert ep.calls == [("before_read", key_c),
                            ("before_read", key_c)]
        assert owner.check() == held
        assert not reached
