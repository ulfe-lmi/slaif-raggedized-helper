"""Bounded original support expansion over the exact retained enriched
pin (PAR-013-ORIGINAL-SUPPORT-A).

The fixed private seam
(``evidence_original_support.expand_retained_original_support``)
extends the reviewed original excerpt boundary over one active held
enriched pin and its exact retained catalog: the caller supplies the
already selected admitted target hit (one retained catalog row and
one native block span in character offsets, carrying the expected
immutable revision, scope digest and retained chunk/representation
identity), one bounded support plan - the accepted support reference
(the derived context annotation record of the target row's accepted
member), the explicit neighbor chunks and links, and a bounded
explicit expansion reason - the target's verified COMPLETE
contextualization owner declaration, the caller's trusted annotation
configuration (template, pinned policy identity, current policy
observation and optional typed runtime), and optionally one complete
coherent warning unit over the same admitted original, with the
trusted owner's current-authorization observation and one
caller-established fixed monotonic end:

- one genuine deterministic positive over one actual final enriched
  publication from the actual staged builder output of the genuinely
  newly admitted extended original: the actual generation-1 selection
  is acquired under its expected identity, the held snapshot identity
  is observed at every authorization boundary, the released unit
  starts with the literal selected interval of the hit block only -
  the unselected prefix and suffix are absent - and the authorized
  addition is the verified native source fragments of the actual
  verified contributor row's bound neighbor chunk whose blocks the
  accepted support reference admits, releasing the literal additional
  original line b'world' - the final line of the admitted bytes,
  independently asserted and absent from the target chunk text -
  exactly once; the target's support authority is the existing
  verified COMPLETE contextualization owner bound to the exact
  accepted member of that retained row through the retained
  membership reference, so a detached caller record or relation
  yields no evidence;
- the warning partial-overlap case: the released warning's verified
  span joins the unit as the deliberate coherent addition with its
  matching qualifier and recorded reason, and the partially
  overlapping selected and warning ranges merge per block so the
  repeated original text appears exactly once without losing the
  original byte and offset correspondence;
- the distant referent: the exact retained contributor rows and the
  accepted support relation admit a neighbor even when the retained
  link records prove it is not the target's immediate neighbor, and
  the released unit is the literal selected interval only;
- the approved citation projection: the finished coherent unit's
  exact ordered text is carried as one or more disjoint
  citation-safe pieces by the deterministic advancing cursor
  partition - a focused direct oracle proves a legal partial overlap
  emits disjoint pieces without duplication, a contained fragment
  never re-emits covered bytes and a gap stays a fixed refusal -
  each piece bound to an actual authorized retained row and a
  verified native source fragment for that row,
  preserving the exact chunk and representation identity, revision
  and admitted scope, original block length, extraction, anchor,
  character range and span digest, with each original byte
  represented exactly once, the required warning and its qualifier
  in the same coherent unit, and the final current authority
  refusal still yielding no projection;
- a changed current allowance or a current different admitted
  revision or scope digest at the second observation refuses
  content-free before the explicit verified read; a changed current
  allowance at the release observation refuses after the explicit
  verified read has happened;
- the held pin revalidation refuses: an unavailable original at the
  held pin with the explicit verified read proven never reached, and
  a tampered held original detected by the revalidation after the
  second observation with the explicit verified read proven not yet
  happened;
- a mismatched snapshot identity refuses before the read: a
  same-sized different revision, a current different scope digest, a
  different retained chunk or representation identity, and an ordinal
  beyond the retained rows;
- structural refusals after the retained materialization and before
  the explicit verified read: a detached support reference text, one
  that does not admit the selected relation, one of another revision,
  a fabricated neighbor link, a retained link anchored at the wrong
  chunk, a different-revision neighbor, a tampered neighbor fragment
  and the target offered as its own neighbor, each with the held
  catalog and the retained original bundle records as the only
  provenance proof;
- the fixed boundary: a wrong store, a wrong root, an escaped span,
  a non-callable provider, an empty expansion reason, a warning that
  is not a unit and malformed fixed ends all refuse content-free
  before any read.

All synthetic and offline: the owned 127.0.0.1 loopback and the
cached synthetic native fixture are the only execution; the entry
under test starts no worker and loads no model package or weights.
Baseline NOT_RUN. DHA NONE.
"""

import hashlib
import json
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
    make_builder,
    make_generator,
)
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _complete,
    _forbidden_session,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    canonical_map,
    digest,
    wire,
)
from test_enriched_snapshot_file_builder_composition import econtext  # noqa: E402
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    select,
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
    enriched_snapshot_partitions as esp,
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
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_file_builder as bfb,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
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
    evidence_original_support as eos,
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

SPACE_ID = "a" * 64
DEFINITION_FINGERPRINT = "sha256:" + "c" * 64
EXECUTION_FINGERPRINT = "d" * 64

# The audited overlap original: two lines, one block.
DATA = "H\U0001F600e\u0301\nvrstica"
# The genuinely newly admitted extended original: the locked 013-a
# document body followed by the literal final line 'world'.
DOC = (
    "# Caf\u00e9 guide\n\n"
    "Caf\u00e9\u0301 r\u00e9sum\u00e9: na\u00efve caf\u00e9. \u4e16\u754c\u4f60\u597d. "
    "\u041f\u0440\u0438\u0432\u0435\u0442 \u0441\u0432\u0435\u0442.\n\n"
    + "alpha beta gamma delta epsilon. " * 179
    + "world"
)
PRIVATE_RAW = b"private witness"
QUALIFIER = "\u4e16\u754c\u4f60\u597d"
REASON_EXPANSION = "next-chunk neighbor contributes original line absent from the target span"
GRANTS_DENIED = p.Grants(
    schema_version=1,
    corpora=("other",),
    versions=("1",),
    labels=("internal", "restricted"),
)
GRANTS_VERSION = p.Grants(
    schema_version=1,
    corpora=("ctx",),
    versions=("2",),
    labels=("internal", "restricted"),
)
RESTRICTIONS_OTHER = p.Restrictions(schema_version=1, corpora=("other",))


def _tree(root):
    out = {}
    for path in sorted(Path(root).rglob("*")):
        if path.is_file():
            out[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def _source(name, path, raw, title, media, corpus="ctx", labels=("internal",),
            rights="allowed"):
    return dict(
        logical_id=name,
        relative_path=path,
        display_uri="urn:owned-" + name,
        corpus=corpus,
        access_labels=list(labels),
        processing_approved=True,
        redistribution_rights=rights,
        media_type=media,
        version="1",
        title=title,
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
    )


def _parse(values):
    return parse_manifest(json.dumps(dict(schema_version=1, sources=values)).encode()).sources


def _derived(revision, support_blocks, text):
    return p.Derived(
        schema_version=1,
        artifact_id="context",
        origin="context",
        target_revision=revision.revision_id,
        support_blocks=tuple(support_blocks),
        text=text,
    )


def _link(anchor_id, next_id):
    return p.admit_record(
        "Neighbors",
        {
            "schema_version": 1,
            "chunk_id": anchor_id,
            "previous_chunk_id": None,
            "next_chunk_id": next_id,
        },
    )


def _complete_supports(j, target, tmp_path, name, store, server,
                       support_blocks, ctx):
    """Dispatch and (when accepted) publish one owned annotation
    target with the explicit supported blocks and grounded context;
    return the owned handles in the reviewed shape."""
    builder = make_builder(j["registry"], model=v2.MODEL_ROUTE)
    srv = server(
        v2._completed_scenario(
            [
                v2._message_item(
                    f"m_{name}",
                    v2._annotation_json(ctx, list(support_blocks)),
                )
            ]
        )
    )
    generator, _ = make_generator(srv.url)
    built, plan = v2._plan_for(builder, j["rev_a"], j["extraction_id"],
                               j["blocks"], target)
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


@pytest.fixture
def support_world(tmp_path, server):
    """One actual staged enriched snapshot over two genuine originals
    - the audited two-line overlap document and the genuinely newly
    admitted extended original with the literal final line 'world' -
    three actual retained rows (the overlap target, the extended
    target and the actual extended contributor row), the same-sized
    title-changed and private witnesses, all under the locked
    synthetic setup.  The extended target's annotation is completed
    with the explicit supported blocks (the rich multi-codepoint
    block and the extended alpha block) so the accepted support
    relation admits the contributor row's extended alpha fragments."""
    paths, runtime, make = make_native(tmp_path)
    raw_a = DATA.encode()
    raw_b = DOC.encode()
    root0 = tmp_path / "root"
    root0.mkdir()
    (root0 / "a").write_bytes(raw_a)
    (root0 / "x").write_bytes(raw_b)
    (root0 / "x-title").write_bytes(raw_b)
    (root0 / "b").write_bytes(PRIVATE_RAW)
    store = OriginalStore(tmp_path / "store")
    derived_root = v2._store_root(tmp_path, "derived")
    derived = derived_store.Store(derived_root)
    try:
        defs = (
            make(paths[0], "bge_body"),
            make(paths[0], "bge_representation"),
            make(paths[1], "reranker_pair"),
        )
        rev_a = store.admit(root0, _parse([_source("a", "a", raw_a, "Data Titre",
                                                   "text/plain")])[0])
        rev_b = store.admit(root0, _parse([_source("x", "x", raw_b,
                                                   "Caf\u00e9 Titre",
                                                   "text/markdown")])[0])
        # The same-sized different-revision witness: identical bytes,
        # changed title.
        rev_t = store.admit(root0, _parse([_source("x", "x-title", raw_b,
                                                   "Caf\u00e9 Titre 2",
                                                   "text/markdown")])[0])
        # The private scope witness.
        rev_p = store.admit(
            root0,
            _parse([_source("b", "b", PRIVATE_RAW, "Private", "text/plain",
                            corpus="private", labels=("secret",),
                            rights="prohibited")])[0],
        )
        assert rev_t.source.size == rev_b.source.size
        assert rev_t.revision_id != rev_b.revision_id

        md_a, mem_a, item_a, result_a = make_bundle(store, rev_a, defs, runtime)
        md_b, mem_b, item_b, result_b = make_bundle(store, rev_b, defs, runtime)
        # The audited overlap construction, actually chunked.
        assert len(result_a.chunks) == 1 and len(item_a.blocks) == 1
        chunk_a = result_a.chunks[0]
        data_block = item_a.blocks[0]
        a_frags = [f for f in chunk_a.fragments if type(f) is p.SourceFragment]
        assert len(a_frags) == 1 and (a_frags[0].start, a_frags[0].end) == (0, 12)
        a_frag = a_frags[0]
        # The extended original: the richest multi-codepoint chunk is
        # the target; the genuinely admitted final line 'world' lands
        # in a distinct chunk, absent from the target chunk text.
        candidates = [
            (f, c)
            for c in result_b.chunks
            for f in c.fragments
            if type(f) is p.SourceFragment
            and any(ord(ch) > 127 for ch in f.copied_text)
        ]
        assert candidates
        ml_frag, chunk_b0 = max(
            candidates,
            key=lambda pair: sum(1 for ch in pair[0].copied_text if ord(ch) > 127),
        )
        assert len(result_b.chunks) >= 2
        chunk_b3 = result_b.chunks[-1]
        world_frags = [
            f for f in chunk_b3.fragments
            if type(f) is p.SourceFragment and f.copied_text == "world"
        ]
        assert len(world_frags) == 1
        world_frag = world_frags[0]
        assert "world" in chunk_b3.text and "world" not in chunk_b0.text
        ml_block = next(b for b in item_b.blocks if b.block_id == ml_frag.block_id)
        alpha_block = next(b for b in item_b.blocks if b.text.startswith("alpha"))
        assert ml_block.text == (
            "Caf\u00e9\u0301 r\u00e9sum\u00e9: na\u00efve caf\u00e9. "
            + QUALIFIER
            + ". \u041f\u0440\u0438\u0432\u0435\u0442 \u0441\u0432\u0435\u0442.\n"
        )
        assert QUALIFIER in ml_block.text
        qualifier_start = ml_block.text.index(QUALIFIER)
        # The extended alpha block spans the target and the tail
        # chunks; the retained link records keep the two apart.
        assert alpha_block.block_id == world_frag.block_id
        bundle_links_b = {n.chunk_id: n for n in result_b.neighbors}
        link_b0 = bundle_links_b[chunk_b0.chunk_id]
        link_b3 = bundle_links_b[chunk_b3.chunk_id]
        assert link_b3.previous_chunk_id != chunk_b0.chunk_id

        journey_a = dict(
            store=store, rev_a=rev_a,
            registry=p.Registry((rev_a,), (item_a.dependency,), item_a.blocks),
            blocks=item_a.blocks,
            extraction_id=item_a.dependency.extraction_id,
        )
        journey_b = dict(
            store=store, rev_a=rev_b,
            registry=p.Registry((rev_b,), (item_b.dependency,), item_b.blocks),
            blocks=item_b.blocks,
            extraction_id=item_b.dependency.extraction_id,
        )
        b3_source_frags = [f for f in chunk_b3.fragments
                           if type(f) is p.SourceFragment]
        widest_b3 = max(b3_source_frags, key=lambda f: f.end - f.start)
        ctx_a = v2._grounded_context(a_frag)
        ctx_b0 = v2._grounded_context(ml_frag)
        ctx_b3 = v2._grounded_context(widest_b3)
        h_a = _complete(journey_a, chunk_a, tmp_path, "sup-a", derived, server)
        h_b0 = _complete_supports(
            journey_b,
            chunk_b0,
            tmp_path,
            "sup-b0",
            derived,
            server,
            (ml_block.block_id, alpha_block.block_id),
            ctx_b0,
        )
        h_b3 = _complete(journey_b, chunk_b3, tmp_path, "sup-b3", derived, server)
        for h in (h_a, h_b0, h_b3):
            assert h[3].status == "RUNNING" and h[5].count("/v1/responses") == 1
        assert h_a[4] == ctx_a
        assert h_b0[4] == ctx_b0
        assert h_b3[4] == ctx_b3
        bundle_a_id = ingestion_store.publish(store, derived, md_a, mem_a)
        bundle_b_id = ingestion_store.publish(store, derived, md_b, mem_b)
        bundle_a = ingestion_store.load(store, derived, bundle_a_id)
        bundle_b = ingestion_store.load(store, derived, bundle_b_id)
        scope_a_dump = bundle_a.scope.model_dump(mode="json")
        scope_b_dump = bundle_b.scope.model_dump(mode="json")
        assert (scope_b_dump["corpus"], scope_b_dump["version"],
                scope_b_dump["labels"]) == (scope_a_dump["corpus"],
                                            scope_a_dump["version"],
                                            scope_a_dump["labels"])
        assert chunk_a.policy_id == chunk_b0.policy_id
        partition = schema.fingerprint(
            dict(schema=1, corpus=scope_a_dump["corpus"],
                 version=scope_a_dump["version"], labels=scope_a_dump["labels"])
        )

        reps = {}
        for name, handle, journey, target in (
            ("a", h_a, journey_a, chunk_a),
            ("b0", h_b0, journey_b, chunk_b0),
            ("b3", h_b3, journey_b, chunk_b3),
        ):
            rep = er._owned_enriched_render(
                handle[2],
                handle[1].plan_bytes,
                handle[0],
                original=journey["rev_a"],
                registry=journey["registry"],
                approved_blocks=journey["blocks"],
                target=target,
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=v2.POLICY,
                store=derived,
                definition=defs[1],
                native_runtime=runtime,
            )
            assert rep.count == nt.count(defs[1], runtime, rep.text)
            reps[name] = rep

        vectors = []
        for i in range(3):
            vector = np.zeros(1024, dtype="<f4")
            vector[i] = 1.0
            vectors.append(vector)
        matrix = np.stack([vectors[2], vectors[1], vectors[0]])
        enc = vector_codec.encode(matrix, bs.POLICY)
        header = dict(
            space_id=SPACE_ID,
            definition_fingerprint=DEFINITION_FINGERPRINT,
            representation_policy_fingerprint=schema.fingerprint(
                dict(
                    kind=esr.ENRICHED_POLICY_KIND,
                    enriched_policy=asdict(rr.EnrichedPolicy()),
                    batch_policy=asdict(rr.BatchPolicy()),
                )
            )[7:],
            chunk_policy_fingerprint=chunk_b0.policy_id.removeprefix("sha256:"),
            normalization_policy_id=embedding_vectors.POLICY_ID,
        )

        def entry(name, rep, bundle, bundle_id):
            return dict(
                chunk_id=rep.chunk_id,
                revision_id=rep.revision_id,
                extraction_id=rep.extraction_id,
                representation_id=rep.representation_id,
                rendered_sha256=rep.rendered_sha256,
                source_scope_sha256=schema.fingerprint(
                    dict(
                        kind="embedding-source-scope-v1",
                        scope=rep.scope.model_dump(mode="json"),
                    )
                )[7:],
                input_sha256=rep.count.input_sha256,
                token_count=rep.count.count,
                bundle_container_id=bundle_id,
                bundle_metadata_sha256=digest(bundle.metadata_json),
            )

        entries = [
            entry("a", reps["a"], bundle_a, bundle_a_id),
            entry("b0", reps["b0"], bundle_b, bundle_b_id),
            entry("b3", reps["b3"], bundle_b, bundle_b_id),
        ]
        entries.sort(key=lambda r: (r["chunk_id"], r["representation_id"]))
        r0, r1, r2 = entries

        def stored_row(entry):
            return {
                k: entry[k]
                for k in (
                    "chunk_id", "revision_id", "extraction_id",
                    "representation_id", "rendered_sha256",
                    "source_scope_sha256", "input_sha256", "token_count",
                )
            }

        batch_obj = dict(
            schema=1,
            kind="embedding-batch-v1",
            dependencies=dict(
                space_id=SPACE_ID,
                inventory_id="b" * 64,
                definition_fingerprint="c" * 64,
                execution_fingerprint=EXECUTION_FINGERPRINT,
                tokenizer_sha256=defs[1].sha256,
                representation_policy_fingerprint=header[
                    "representation_policy_fingerprint"],
                normalization_policy_id=embedding_vectors.POLICY_ID,
            ),
            rows=[stored_row(r2), stored_row(r1), stored_row(r0)],
            vector_container_sha256=enc.container_sha256,
            vector_payload_sha256=enc.payload_sha256,
            codec_policy_fingerprint=bs.POLICY.fingerprint(),
        )
        batch_metadata = wire(batch_obj)
        batch_id = bs.publish(derived, batch_metadata, enc.container)
        wire_rows = [
            rrs.Row(
                ordinal=i,
                partition_id=partition,
                partition_row=i,
                chunk_id=entry["chunk_id"],
                revision_id=entry["revision_id"],
                extraction_id=entry["extraction_id"],
                representation_id=entry["representation_id"],
                rendered_sha256=entry["rendered_sha256"],
                source_scope_sha256=entry["source_scope_sha256"],
                input_sha256=entry["input_sha256"],
                token_count=entry["token_count"],
                bundle_container_id=entry["bundle_container_id"],
                bundle_metadata_sha256=entry["bundle_metadata_sha256"],
                batch_container_id=batch_id,
                batch_metadata_sha256=digest(batch_metadata),
                batch_row=2 - i,
                execution_fingerprint=EXECUTION_FINGERPRINT,
            )
            for i, entry in enumerate(entries)
        ]
        map_bytes = canonical_map(header, wire_rows)

        rroot = tmp_path / "enriched-root"
        rroot.mkdir(mode=0o700)
        owners = (
            esp.OwnerDeclaration(chunk_a.chunk_id, h_a[2], h_a[1].plan_bytes, h_a[0]),
            esp.OwnerDeclaration(chunk_b0.chunk_id, h_b0[2], h_b0[1].plan_bytes, h_b0[0]),
            esp.OwnerDeclaration(chunk_b3.chunk_id, h_b3[2], h_b3[1].plan_bytes, h_b3[0]),
        )
        owners_by_name = {"a": owners[0], "b0": owners[1], "b3": owners[2]}
        d = dict(store=store, derived=derived)
        staged = bfb.build_enriched(
            store,
            derived,
            map_bytes,
            tuple(sorted((bundle_a_id, bundle_b_id))),
            (),
            econtext(),
            owners=owners,
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
        )
        final = final_id_of(staged.core_bytes)
        published = publish(d, rroot, staged.core_bytes, staged.files, owners=owners)
        assert published.created and published.snapshot_id == final
        select(d, rroot, final, owners=owners)

        observation = [v2.POLICY]
        owner = pin.PinOwner()
        owner._acquire_expected_enriched_selected_data(
            store,
            derived,
            str(rroot),
            final,
            1,
            end=time.monotonic() + 30.0,
            owners=owners,
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: observation[0],
        )
        assert owner.state == "ACTIVE"
        captured = owner.check(deadline_ms=30000)
        core_sha256 = captured.pointer.core_sha256
        assert captured.pointer.snapshot_id == final

        # The actual retained row ordering and identities in the held
        # catalog.
        held = catalog.load_retained_enriched_catalog(
            owner, store, derived, str(rroot), deadline_ms=30000
        )
        row_index = {
            json.loads(r.declaration_bytes)["chunk_id"]: i
            for i, r in enumerate(held.rows)
        }
        rows = {}
        for name, chunk, revision, document in (
            ("a", chunk_a, rev_a, "a"),
            ("b0", chunk_b0, rev_b, "x"),
            ("b3", chunk_b3, rev_b, "x"),
        ):
            i = row_index[chunk.chunk_id]
            row = held.rows[i]
            declaration = json.loads(row.declaration_bytes)
            assert declaration["chunk_id"] == chunk.chunk_id
            assert declaration["revision_id"] == revision.revision_id
            rows[name] = dict(
                ordinal=i,
                revision_id=revision.revision_id,
                document_id=document,
                scope_sha256=hashlib.sha256(row.scope_bytes).hexdigest(),
                representation_id=row.representation_id,
            )
        assert len(held.rows) == 3

        # The verified contributor row chunk carries the literal
        # 'world' fragment of the extended alpha block.
        alpha_start = min(f.start for f in b3_source_frags
                          if f.block_id == alpha_block.block_id)
        alpha_end = max(f.end for f in b3_source_frags
                        if f.block_id == alpha_block.block_id)
        # The contributor row's verified alpha fragments tile the
        # chunk text contiguously: the merged interval spanning them
        # has no single fragment - or single retained row fragment -
        # that covers it.
        b3_alpha_frags = tuple(
            sorted(
                (f for f in b3_source_frags
                 if f.block_id == alpha_block.block_id),
                key=lambda f: f.start,
            )
        )
        assert len(b3_alpha_frags) >= 2
        assert b3_alpha_frags[0].start == alpha_start
        assert b3_alpha_frags[-1].end == alpha_end
        for prev_f, next_f in zip(b3_alpha_frags, b3_alpha_frags[1:]):
            assert prev_f.end == next_f.start

        yield dict(
            store=store,
            store_root=store.root,
            derived=derived,
            derived_root=derived_root,
            root=rroot,
            final=final,
            core_sha256=core_sha256,
            catalog_id=held.catalog_id,
            owner=owner,
            rev_a=rev_a,
            rev_b=rev_b,
            rev_t=rev_t,
            rev_p=rev_p,
            raw_a=raw_a,
            raw_b=raw_b,
            chunk_a=chunk_a,
            data_block=data_block,
            a_frag=a_frag,
            chunk_b0=chunk_b0,
            ml_block=ml_block,
            ml_frag=ml_frag,
            alpha_block=alpha_block,
            widest_b3=widest_b3,
            chunk_b3=chunk_b3,
            world_frag=world_frag,
            alpha_start=alpha_start,
            alpha_end=alpha_end,
            b3_alpha_frags=b3_alpha_frags,
            qualifier_start=qualifier_start,
            rows=rows,
            scope_a=p.catalog((rev_a,))[0],
            scope_b=p.catalog((rev_b,))[0],
            scope_t=p.catalog((rev_t,))[0],
            scope_p=p.catalog((rev_p,))[0],
            ctx_a=ctx_a,
            ctx_b0=ctx_b0,
            ctx_b3=ctx_b3,
            support_a=_derived(rev_a, (data_block.block_id,), ctx_a),
            support_b=_derived(rev_b, (ml_block.block_id, alpha_block.block_id),
                               ctx_b0),
            support_b3=_derived(rev_b, (alpha_block.block_id,), ctx_b3),
            link_b0=link_b0,
            link_b3=link_b3,
            owners=owners,
            owners_by_name=owners_by_name,
        )
    finally:
        derived.close()
        store.close()


def _authority(d, name, grants=GRANTS_OK, restrictions=None, revision_id=None,
               scope_sha256=None):
    row = d["rows"][name]
    return se.ExcerptAuthority(
        grants,
        restrictions,
        row["document_id"],
        row["revision_id"] if revision_id is None else revision_id,
        row["scope_sha256"] if scope_sha256 is None else scope_sha256,
    )


def _provider(state, reads=None):
    boundaries = []
    admissions = []
    marks = [] if reads is not None else None

    def provider(boundary, admission):
        boundaries.append(boundary)
        admissions.append(admission)
        if marks is not None:
            marks.append(len(reads))
        return state[min(len(boundaries) - 1, len(state) - 1)]

    provider.boundaries = boundaries
    provider.admissions = admissions
    provider.marks = marks
    return provider


def _read_trace(store, monkeypatch):
    original_read = store.read_verified
    reads = []

    def wrapper(revision_id, *, max_bytes):
        # The adjacent recheck and explicit support read can use the same cap.
        reads.append((revision_id, max_bytes, sys._getframe(1).f_code))
        return original_read(revision_id, max_bytes=max_bytes)

    monkeypatch.setattr(store, "read_verified", wrapper)
    return reads


def _exact_read_index(reads, start, size):
    support = se.verify_original_read.__code__
    adjacent = ingestion_store._load.__code__
    indices = []
    for i, (_, cap, caller) in enumerate(reads[start:], start):
        if caller is not adjacent and (caller is support or cap == size):
            assert caller is support and cap == size
            indices.append(i)
    assert len(indices) <= 1
    return indices[0] if indices else None


def _plan(d, support, neighbors=(), links=(), reason=REASON_EXPANSION):
    return eos.SupportPlan(
        support=support,
        neighbors=tuple(neighbors),
        links=tuple(links),
        expansion_reason=reason,
    )


def _expand(d, name, block_id, start, end, plan, provider, warning=None,
            hit_overrides=None, root=None, store=None, owner=None,
            end_value=None, annotation_owner=None):
    row = d["rows"][name]
    chunk_by_name = {"a": d["chunk_a"], "b0": d["chunk_b0"], "b3": d["chunk_b3"]}
    chunk_id = chunk_by_name[name].chunk_id
    hit = se.OriginalHit(
        row["ordinal"],
        row["revision_id"],
        row["scope_sha256"],
        chunk_id,
        row["representation_id"],
        block_id,
        start,
        end,
    )
    hit = {
        "ordinal": hit.ordinal,
        "revision_id": hit.revision_id,
        "scope_sha256": hit.scope_sha256,
        "chunk_id": hit.chunk_id,
        "representation_id": hit.representation_id,
        "block_id": hit.block_id,
        "start": hit.start,
        "end": hit.end,
    }
    if hit_overrides:
        hit.update(hit_overrides)
    hit = se.OriginalHit(**hit)
    return eos.expand_retained_original_support(
        store if store is not None else d["store"],
        d["derived"],
        str(root if root is not None else d["root"]),
        owner if owner is not None else d["owner"],
        hit,
        plan,
        provider,
        end=end_value if end_value is not None else time.monotonic() + 30.0,
        annotation_owner=(
            annotation_owner
            if annotation_owner is not None
            else d["owners_by_name"][name]
        ),
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        warning=warning,
    )


def test_support_expansion_releases_literal_original_bytes(
    support_world, monkeypatch, tmp_path
):  # noqa: F811
    d = support_world
    reached = _forbidden_session(monkeypatch)
    pre_trees = {
        str(d["store_root"]): _tree(d["store_root"]),
        str(d["derived_root"]): _tree(d["derived_root"]),
        str(d["root"]): _tree(d["root"]),
    }

    reads = _read_trace(d["store"], monkeypatch)
    provider = _provider([_authority(d, "b0")], reads)
    unit = _expand(
        d,
        "b0",
        d["ml_block"].block_id,
        5,
        35,
        _plan(d, d["support_b"], neighbors=(d["chunk_b3"],),
              links=(d["link_b0"],)),
        provider,
    )

    # The fixed boundary sequence over the exact held pin.
    assert provider.boundaries == ["before_read", "before_read", "before_return"]
    # The held snapshot identity at every observation.
    for admission in provider.admissions:
        assert admission == se.ExcerptAdmission(d["final"], d["core_sha256"])
    # The exact one explicit verified read of the concrete admitted
    # original revision at the exact declared source size, positioned
    # after the second before_read observation and before the release
    # observation.
    size = len(d["raw_b"])
    read_index = _exact_read_index(reads, 0, size)
    assert provider.marks[1] <= read_index < provider.marks[2]
    assert reads[read_index][:2] == (d["rev_b"].revision_id, size)
    assert (d["rev_b"].revision_id, size, ingestion_store._load.__code__) in reads[:read_index]
    # The unit starts with the literal selected interval of the hit
    # block only - the unselected prefix and suffix are absent - plus
    # the authorized addition, the verified native source fragments
    # of the bound neighbor chunk whose blocks the accepted support
    # reference admits, in native block order.
    assert [
        (s.block_id, s.anchor, s.start, s.end) for s in unit.spans
    ] == [
        (d["ml_block"].block_id, d["ml_block"].anchor, 5, 35),
        (d["alpha_block"].block_id, d["alpha_block"].anchor,
         d["alpha_start"], d["alpha_end"]),
    ]
    assert unit.spans[0].excerpt_bytes == d["ml_block"].text[5:35].encode()
    assert unit.spans[1].excerpt_bytes == d["alpha_block"].text[
        d["alpha_start"]: d["alpha_end"]
    ].encode()
    # The exact retained original bytes: the selected interval only,
    # never the whole fragment, plus the admitted neighbor addition.
    assert unit.original_bytes == (
        d["ml_block"].text[5:35].encode()
        + d["alpha_block"].text[d["alpha_start"]: d["alpha_end"]].encode()
    )
    # The literal additional original line, independently asserted:
    # the final line of the admitted bytes, absent from the target
    # chunk text, released exactly once.
    assert unit.original_bytes.count(b"world") == 1
    assert b"world" not in d["chunk_b0"].text.encode()
    assert d["raw_b"].endswith(b"world")
    # The literal final line is carried inside the released neighbor
    # span of the extended alpha block.
    assert unit.spans[1].start <= d["world_frag"].start
    assert d["world_frag"].end <= unit.spans[1].end
    # The approved citation projection: the finished coherent unit's
    # exact ordered text as one or more disjoint citation-safe
    # pieces, each piece covered by an actual authorized retained row
    # and a verified native source fragment for that row, preserving
    # the unit's source bytes with each original byte represented
    # exactly once.
    assert b"".join(x.excerpt_bytes for x in unit.excerpts) \
        == unit.original_bytes
    ml_pieces = [
        x for x in unit.excerpts if x.block_id == d["ml_block"].block_id
    ]
    alpha_pieces = [
        x for x in unit.excerpts
        if x.block_id == d["alpha_block"].block_id
    ]
    # The literal selected interval is one piece on the target row;
    # the merged neighbor interval spanning two or more source
    # fragments is representable without duplication as one disjoint
    # piece per fragment on the contributor row.
    assert [(x.start, x.end) for x in ml_pieces] == [(5, 35)]
    assert [(x.start, x.end) for x in alpha_pieces] == [
        (f.start, f.end) for f in d["b3_alpha_frags"]
    ]
    held_chunks = {
        d["chunk_b0"].chunk_id: d["chunk_b0"],
        d["chunk_b3"].chunk_id: d["chunk_b3"],
    }
    held_rows = {
        d["chunk_b0"].chunk_id: d["rows"]["b0"],
        d["chunk_b3"].chunk_id: d["rows"]["b3"],
    }
    for x in unit.excerpts:
        row_chunk = held_chunks[x.chunk_id]
        row = held_rows[x.chunk_id]
        # Each piece lies within its held row: one verified native
        # source fragment of that row's chunk covers it.
        covering = [
            f for f in row_chunk.fragments
            if type(f) is p.SourceFragment
            and f.block_id == x.block_id
            and f.start <= x.start and x.end <= f.end
        ]
        assert len(covering) == 1
        assert x.representation_id == row["representation_id"]
        assert x.scope_sha256 == row["scope_sha256"]
        assert x.scope.revision_id == d["rev_b"].revision_id
        assert x.document_id == "x"
        assert x.revision_id == d["rev_b"].revision_id
        assert x.version == "1"
        assert x.title == "Caf\u00e9 Titre"
        assert x.source_sha256 == d["rev_b"].source.sha256
        assert x.snapshot_id == d["final"]
        assert x.catalog_id == d["catalog_id"]
        assert x.excerpt_sha256 == hashlib.sha256(x.excerpt_bytes).hexdigest()
        assert x.authority_sha256 == se._authority_hash(
            GRANTS_OK, None, "x", d["rev_b"].revision_id,
            row["scope_sha256"],
        )
        assert (x.authorization_status, x.qualification) == (
            "SUPPLIED_SCOPE_CHECKS_ONLY", "NOT_QUALIFIED")
    assert ml_pieces[0].chunk_id == d["chunk_b0"].chunk_id
    assert ml_pieces[0].extraction_id == d["chunk_b0"].extraction_id
    assert ml_pieces[0].anchor == d["ml_block"].anchor
    assert ml_pieces[0].block_chars == len(d["ml_block"].text)
    assert ml_pieces[0].block_text_sha256 == d["ml_block"].text_sha256
    assert all(
        x.chunk_id == d["chunk_b3"].chunk_id
        and x.extraction_id == d["chunk_b3"].extraction_id
        and x.anchor == d["alpha_block"].anchor
        and x.block_chars == len(d["alpha_block"].text)
        and x.block_text_sha256 == d["alpha_block"].text_sha256
        for x in alpha_pieces
    )
    # The generated annotation text supplies no source evidence.
    assert b"fixture" not in unit.original_bytes
    # The held snapshot, retained catalog and exact revision
    # identities are preserved in the released unit.
    assert unit.snapshot_id == d["final"]
    assert unit.catalog_id == d["catalog_id"]
    assert unit.chunk_id == d["chunk_b0"].chunk_id
    assert unit.representation_id == d["rows"]["b0"]["representation_id"]
    assert unit.scope_sha256 == d["rows"]["b0"]["scope_sha256"]
    assert unit.scope.revision_id == d["rev_b"].revision_id
    assert unit.scope.document_id == "x"
    assert unit.revision_id == d["rev_b"].revision_id
    assert unit.document_id == "x"
    assert unit.version == "1"
    assert unit.title == "Caf\u00e9 Titre"
    assert unit.source_sha256 == d["rev_b"].source.sha256
    assert unit.original_bytes_sha256 == hashlib.sha256(unit.original_bytes).hexdigest()
    assert unit.expansion_reason == REASON_EXPANSION
    assert unit.neighbor_chunk_ids == (d["chunk_b3"].chunk_id,)
    # No warning supplied: no warning bytes, no qualifier, no reason.
    assert unit.warning_bytes is None
    assert unit.qualifier_bytes is None
    assert unit.warning_status == "NONE"
    assert unit.warning_reason is None
    assert (
        unit.authorization_status,
        unit.qualification,
    ) == ("SUPPLIED_SCOPE_CHECKS_ONLY", "NOT_QUALIFIED")
    assert unit.authority_sha256 == se._authority_hash(
        GRANTS_OK, None, "x", d["rev_b"].revision_id, d["rows"]["b0"]["scope_sha256"]
    )
    # The scope witnesses at the contributor level: matching grant
    # True, absent grants False, version-mismatched False,
    # restriction exclusion False, and the private corpus False.
    assert p.reader_allows(d["scope_b"], GRANTS_OK) is True
    assert p.reader_allows(d["scope_b"], None) is False
    assert p.reader_allows(d["scope_b"], GRANTS_VERSION) is False
    assert p.reader_allows(d["scope_b"], GRANTS_OK, RESTRICTIONS_OTHER) is False
    assert p.reader_allows(d["scope_p"], GRANTS_OK) is False
    assert not reached
    # The held snapshot is unchanged.
    assert (
        {
            str(d["store_root"]): _tree(d["store_root"]),
            str(d["derived_root"]): _tree(d["derived_root"]),
            str(d["root"]): _tree(d["root"]),
        }
        == pre_trees
    )


def test_support_warning_partial_overlap_merges_per_block(
    support_world, monkeypatch
):  # noqa: F811
    d = support_world
    pre_trees = {
        str(d["store_root"]): _tree(d["store_root"]),
        str(d["derived_root"]): _tree(d["derived_root"]),
        str(d["root"]): _tree(d["root"]),
    }
    line = d["ml_block"].text
    reads = _read_trace(d["store"], monkeypatch)
    provider = _provider([_authority(d, "b0")], reads)
    # The released warning's verified span partially overlaps the
    # literal selected interval and extends it; the merged range
    # keeps the original text exactly once with the byte and offset
    # correspondence kept.
    unit = _expand(
        d,
        "b0",
        d["ml_block"].block_id,
        5,
        35,
        _plan(d, d["support_b"], neighbors=(d["chunk_b3"],),
              links=(d["link_b0"],)),
        provider,
        warning=eos.WarningUnit(
            block_id=d["ml_block"].block_id,
            start=0,
            end=len(line),
            qualifier_start=d["qualifier_start"],
            qualifier_end=d["qualifier_start"] + len(QUALIFIER),
        ),
    )

    assert provider.boundaries == ["before_read", "before_read", "before_return"]
    size = len(d["raw_b"])
    read_index = _exact_read_index(reads, 0, size)
    assert provider.marks[1] <= read_index < provider.marks[2]
    assert reads[read_index][:2] == (d["rev_b"].revision_id, size)
    # The deliberately added warning span extends the selected
    # interval; the per-block merge of the partially overlapping
    # ranges keeps one retained copy.
    assert [
        (s.block_id, s.anchor, s.start, s.end) for s in unit.spans
    ] == [
        (d["ml_block"].block_id, d["ml_block"].anchor, 0, len(line)),
        (d["alpha_block"].block_id, d["alpha_block"].anchor,
         d["alpha_start"], d["alpha_end"]),
    ]
    assert unit.original_bytes == (
        line.encode()
        + d["alpha_block"].text[d["alpha_start"]: d["alpha_end"]].encode()
    )
    assert unit.original_bytes.count(line.encode()) == 1
    assert unit.original_bytes.count(b"world") == 1
    # The warning is released complete with its matching qualifier
    # and recorded reason.
    assert unit.warning_status == "RELEASED"
    assert unit.warning_reason == eos.WARNING_REASON
    assert unit.warning_bytes == line.encode()
    assert unit.qualifier_bytes == QUALIFIER.encode()
    assert unit.snapshot_id == d["final"]
    assert unit.catalog_id == d["catalog_id"]
    assert unit.revision_id == d["rev_b"].revision_id
    # The projection keeps the required warning and its qualifier
    # together in the same coherent unit: the merged warning interval
    # is one retained piece, each original byte exactly once.
    assert b"".join(x.excerpt_bytes for x in unit.excerpts) \
        == unit.original_bytes
    ml_pieces = [
        x for x in unit.excerpts if x.block_id == d["ml_block"].block_id
    ]
    alpha_pieces = [
        x for x in unit.excerpts
        if x.block_id == d["alpha_block"].block_id
    ]
    assert [(x.start, x.end) for x in ml_pieces] == [(0, len(line))]
    assert [(x.start, x.end) for x in alpha_pieces] == [
        (f.start, f.end) for f in d["b3_alpha_frags"]
    ]
    assert all(x.chunk_id == d["chunk_b0"].chunk_id for x in ml_pieces)
    assert all(
        x.representation_id == d["rows"]["b0"]["representation_id"]
        for x in ml_pieces
    )
    assert all(x.chunk_id == d["chunk_b3"].chunk_id for x in alpha_pieces)
    assert all(
        x.representation_id == d["rows"]["b3"]["representation_id"]
        for x in alpha_pieces
    )
    # The held snapshot is unchanged.
    assert (
        {
            str(d["store_root"]): _tree(d["store_root"]),
            str(d["derived_root"]): _tree(d["derived_root"]),
            str(d["root"]): _tree(d["root"]),
        }
        == pre_trees
    )


NO_PROVIDER = object()


def test_support_refusals(support_world, monkeypatch, tmp_path):  # noqa: F811
    d = support_world
    pre_trees = {
        str(d["store_root"]): _tree(d["store_root"]),
        str(d["derived_root"]): _tree(d["derived_root"]),
        str(d["root"]): _tree(d["root"]),
    }
    reads = _read_trace(d["store"], monkeypatch)
    size = len(d["raw_b"])
    ml = d["ml_block"].block_id
    plan = _plan(d, d["support_b"], neighbors=(d["chunk_b3"],),
                 links=(d["link_b0"],))

    def run(hit_overrides=None, plan_value=None, provider=NO_PROVIDER,
            end_value=None, warning=None, name="b0", block_id=ml, start=5,
            endv=35, store=None, owner=None, root=None, annotation_owner=None):
        provider = (
            _provider([_authority(d, name)], reads)
            if provider is NO_PROVIDER
            else provider
        )
        with pytest.raises(eos.EvidenceOriginalSupportError):
            _expand(
                d,
                name,
                block_id,
                start,
                endv,
                plan_value if plan_value is not None else plan,
                provider,
                hit_overrides=hit_overrides,
                warning=warning,
                end_value=end_value,
                store=store,
                owner=owner,
                root=root,
                annotation_owner=annotation_owner,
            )
        return provider

    # The support authority binds through the verified COMPLETE
    # owner and the retained membership reference: a detached caller
    # record or relation yields no evidence, and every such refusal
    # happens after the retained materialization, under the two
    # before_read observations, before the explicit verified read.
    # A detached support text ...
    before = len(reads)
    provider = run(
        plan_value=_plan(d, d["support_b"].model_copy(
            update={"text": "detached"}),
            neighbors=(d["chunk_b3"],), links=(d["link_b0"],))
    )
    assert (
        provider.boundaries == ["before_read", "before_read"]
        and _exact_read_index(reads, before, size) is None
    )
    # ... one that does not admit the selected relation ...
    before = len(reads)
    provider = run(
        plan_value=_plan(d, d["support_b"].model_copy(
            update={"support_blocks": (ml,)}),
            neighbors=(d["chunk_b3"],), links=(d["link_b0"],))
    )
    assert (
        provider.boundaries == ["before_read", "before_read"]
        and _exact_read_index(reads, before, size) is None
    )
    # ... one of another admitted revision, a caller-supplied derived
    # record that provides no accepted retained artifact binding ...
    before = len(reads)
    provider = run(
        plan_value=_plan(d, _derived(d["rev_t"], (ml,), d["ctx_b0"]),
                        neighbors=(d["chunk_b3"],), links=(d["link_b0"],))
    )
    assert (
        provider.boundaries == ["before_read", "before_read"]
        and _exact_read_index(reads, before, size) is None
    )
    # ... a fabricated neighbor link, a retained link anchored at the
    # wrong chunk, a different-revision neighbor, a tampered neighbor
    # fragment and the target offered as its own neighbor.
    bad_plans = [
        _plan(d, d["support_b"],
              neighbors=(d["chunk_b3"],),
              links=(_link(d["chunk_b0"].chunk_id, d["chunk_b3"].chunk_id),)),
        _plan(d, d["support_b"],
              neighbors=(d["chunk_b3"],), links=(d["link_b3"],)),
        _plan(d, d["support_b"], neighbors=(d["chunk_b0"],),
              links=(d["link_b0"],)),
    ]
    foreign_chunk = p.Chunk(
        schema_version=1,
        chunk_id="temp",
        revision_id=d["rev_t"].revision_id,
        extraction_id=d["chunk_b0"].extraction_id,
        policy_id=d["chunk_b0"].policy_id,
        fragments=(
            p.SourceFragment(
                schema_version=1,
                kind="source",
                block_id=ml,
                start=0,
                end=5,
                copied_text=d["ml_block"].text[0:5],
            ),
        ),
        text=d["ml_block"].text[0:5],
        text_sha256=hashlib.sha256(d["ml_block"].text[0:5].encode()).hexdigest(),
    )
    foreign_chunk = p.admit_record(
        "Chunk",
        foreign_chunk.model_copy(
            update={"chunk_id": p.chunk_id(foreign_chunk)}
        ).model_dump_json().encode(),
    )
    foreign_link = _link(d["chunk_b0"].chunk_id, foreign_chunk.chunk_id)
    bad_plans.append(
        _plan(d, d["support_b"], neighbors=(foreign_chunk,),
              links=(foreign_link,))
    )
    tampered = p.Chunk(
        schema_version=1,
        chunk_id="temp",
        revision_id=d["rev_b"].revision_id,
        extraction_id=d["chunk_b0"].extraction_id,
        policy_id=d["chunk_b0"].policy_id,
        fragments=(
            p.SourceFragment(
                schema_version=1,
                kind="source",
                block_id=ml,
                start=0,
                end=5,
                copied_text="tampered",
            ),
        ),
        text="tampered",
        text_sha256=hashlib.sha256(b"tampered").hexdigest(),
    )
    tampered = p.admit_record(
        "Chunk",
        tampered.model_copy(update={"chunk_id": p.chunk_id(tampered)})
        .model_dump_json()
        .encode(),
    )
    tampered_link = _link(d["chunk_b0"].chunk_id, tampered.chunk_id)
    bad_plans.append(
        _plan(d, d["support_b"], neighbors=(tampered,),
              links=(tampered_link,))
    )
    for bad_plan in bad_plans:
        before = len(reads)
        provider = run(plan_value=bad_plan)
        assert (
            provider.boundaries == ["before_read", "before_read"]
            and _exact_read_index(reads, before, size) is None
        )

    # A current distinct authorizing rule or admitted identity at the
    # second observation refuses after the retained materialization
    # and before the explicit verified read.
    for state in (
        [_authority(d, "b0"), _authority(d, "b0", grants=GRANTS_DENIED)],
        [_authority(d, "b0"), _authority(d, "b0", grants=None)],
        [_authority(d, "b0"), _authority(d, "b0", restrictions=RESTRICTIONS_OTHER)],
        [_authority(d, "b0"),
         _authority(d, "b0", revision_id=d["rev_t"].revision_id)],
        [_authority(d, "b0"),
         _authority(d, "b0",
                    scope_sha256=hashlib.sha256(
                        se._json(d["scope_t"].model_dump(mode="json"))
                    ).hexdigest())],
    ):
        before = len(reads)
        provider = run(provider=_provider(state, reads))
        assert provider.boundaries == ["before_read", "before_read"]
        assert _exact_read_index(reads, before, size) is None

    # A changed current allowance at the release observation refuses
    # after the explicit verified read: the read lands after the
    # second observation, and the final current authority refusal
    # yields no unit and therefore no projection.
    for state in (
        [_authority(d, "b0"), _authority(d, "b0"),
         _authority(d, "b0", grants=GRANTS_DENIED)],
        [_authority(d, "b0"), _authority(d, "b0"),
         _authority(d, "b0", restrictions=RESTRICTIONS_OTHER)],
    ):
        before = len(reads)
        provider = _provider(state, reads)
        released = None
        with pytest.raises(eos.EvidenceOriginalSupportError):
            released = _expand(d, "b0", ml, 5, 35, plan, provider)
        assert released is None
        assert provider.boundaries == ["before_read", "before_read", "before_return"]
        assert (
            provider.marks[1]
            <= _exact_read_index(reads, before, size)
            < provider.marks[2]
        )

    # The held pin revalidation refuses: the unavailable target
    # original at the held pin, with the explicit verified read
    # proven never reached.
    blob_path = d["store_root"] / "blobs" / d["rev_b"].source.sha256
    good_blob = blob_path.read_bytes()
    before = len(reads)
    os.replace(blob_path, blob_path.parent / (blob_path.name + ".hidden"))
    provider = run()
    assert provider.boundaries == []
    assert _exact_read_index(reads, before, size) is None
    os.replace(blob_path.parent / (blob_path.name + ".hidden"), blob_path)
    assert blob_path.read_bytes() == good_blob

    # The held pin revalidation after the second observation detects
    # the changed original state before the explicit verified read:
    # the owned provider withholds the held original's blob during the
    # second observation, and the pin revalidation around the protected
    # read refuses with the read proven not yet happened.
    blob_path2 = d["store_root"] / "blobs" / d["rev_b"].source.sha256
    state = [_authority(d, "b0"), _authority(d, "b0")]
    marker = {"done": False}
    boundaries = []

    def tampering_provider(boundary, admission):
        boundaries.append(boundary)
        if len(boundaries) == 2 and not marker["done"]:
            marker["done"] = True
            os.replace(blob_path2, blob_path2.parent / (blob_path2.name + ".hidden"))
        return state[min(len(boundaries) - 1, len(state) - 1)]

    tampering_provider.boundaries = boundaries
    before = len(reads)
    with pytest.raises(eos.EvidenceOriginalSupportError):
        eos.expand_retained_original_support(
            d["store"],
            d["derived"],
            str(d["root"]),
            d["owner"],
            se.OriginalHit(
                d["rows"]["b0"]["ordinal"],
                d["rows"]["b0"]["revision_id"],
                d["rows"]["b0"]["scope_sha256"],
                d["chunk_b0"].chunk_id,
                d["rows"]["b0"]["representation_id"],
                ml,
                5,
                35,
            ),
            plan,
            tampering_provider,
            end=time.monotonic() + 30.0,
            annotation_owner=d["owners_by_name"]["b0"],
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
        )
    assert tampering_provider.boundaries == ["before_read", "before_read"]
    assert _exact_read_index(reads, before, size) is None
    os.replace(blob_path2.parent / (blob_path2.name + ".hidden"), blob_path2)
    assert blob_path2.read_bytes() == good_blob

    # A mismatched snapshot identity refuses before the read: the
    # same-sized different revision, the current different scope
    # digest, a different retained chunk or representation identity,
    # and an ordinal beyond the retained rows.
    for hit_overrides, owner_name in (
        (dict(revision_id=d["rev_t"].revision_id), "b0"),
        (dict(scope_sha256=hashlib.sha256(
            se._json(d["scope_t"].model_dump(mode="json"))).hexdigest()), "b0"),
        (dict(chunk_id=d["chunk_b3"].chunk_id), "b3"),
        (dict(representation_id=d["rows"]["b3"]["representation_id"]), "b0"),
        (dict(ordinal=len(d["rows"])), "b0"),
    ):
        before = len(reads)
        provider = run(
            hit_overrides=hit_overrides,
            annotation_owner=d["owners_by_name"][owner_name],
        )
        assert provider.boundaries == ["before_read", "before_read"]
        assert _exact_read_index(reads, before, size) is None

    # The fixed boundary refuses before any read.
    before = len(reads)
    for bad_end in (
        0,
        "120000",
        float("inf"),
        time.monotonic() - 1.0,
        time.monotonic() + 125.0,
    ):
        provider = run(end_value=bad_end)
        assert provider.boundaries == []
    with pytest.raises(eos.EvidenceOriginalSupportError):
        _expand(d, "b0", ml, 5, 35, plan, None)
    provider = run(plan_value=_plan(d, d["support_b"],
                                    neighbors=(d["chunk_b3"],),
                                    links=(d["link_b0"],), reason=""))
    assert provider.boundaries == []
    provider = run(name="a", block_id=d["data_block"].block_id, start=0,
                   endv=99, plan_value=_plan(d, d["support_a"]),
                   provider=_provider([_authority(d, "a")], reads))
    assert provider.boundaries == ["before_read", "before_read"]
    provider = run(warning="not a unit")
    assert provider.boundaries == []
    store2 = OriginalStore(tmp_path / "store2")
    provider = run(store=store2)
    assert provider.boundaries == []
    store2.close()
    provider = run(root=str(d["root"]) + "-other")
    assert provider.boundaries == []
    assert _exact_read_index(reads, before, size) is None
    # The held snapshot is unchanged after every refusal.
    assert (
        {
            str(d["store_root"]): _tree(d["store_root"]),
            str(d["derived_root"]): _tree(d["derived_root"]),
            str(d["root"]): _tree(d["root"]),
        }
        == pre_trees
    )


def test_warning_unit_complete_coherent(support_world, monkeypatch):  # noqa: F811
    d = support_world
    pre_trees = {
        str(d["store_root"]): _tree(d["store_root"]),
        str(d["derived_root"]): _tree(d["derived_root"]),
        str(d["root"]): _tree(d["root"]),
    }
    ml = d["ml_block"].block_id
    alpha = d["alpha_block"].block_id
    line = d["ml_block"].text
    plan = _plan(d, d["support_b"], neighbors=(d["chunk_b3"],),
                 links=(d["link_b0"],))

    # A narrower complete unit of the same line, partially
    # overlapping the selected interval: its verified span joins the
    # unit as the deliberate coherent addition and the ranges merge
    # per block with the exact original warning and qualifier bytes.
    reads = _read_trace(d["store"], monkeypatch)
    provider = _provider([_authority(d, "b0")], reads)
    unit = _expand(
        d,
        "b0",
        ml,
        5,
        35,
        plan,
        provider,
        warning=eos.WarningUnit(
            block_id=ml,
            start=19,
            end=len(line),
            qualifier_start=d["qualifier_start"],
            qualifier_end=d["qualifier_start"] + len(QUALIFIER),
        ),
    )
    assert provider.boundaries == ["before_read", "before_read", "before_return"]
    size = len(d["raw_b"])
    read_index = _exact_read_index(reads, 0, size)
    assert provider.marks[1] <= read_index < provider.marks[2]
    assert reads[read_index][:2] == (d["rev_b"].revision_id, size)
    assert [
        (s.block_id, s.start, s.end) for s in unit.spans
    ] == [
        (ml, 5, len(line)),
        (alpha, d["alpha_start"], d["alpha_end"]),
    ]
    assert unit.warning_status == "RELEASED"
    assert unit.warning_reason == eos.WARNING_REASON
    assert unit.warning_bytes == line[19:].encode()
    assert unit.qualifier_bytes == QUALIFIER.encode()

    # The typed refusals after the explicit verified read: a unit
    # span not covered by any verified native fragment of a bound
    # chunk, a unit escaping the block, and a unit over a block of
    # another revision, each with the held snapshot unchanged.
    for warning in (
        eos.WarningUnit(block_id=alpha, start=0, end=10,
                        qualifier_start=0, qualifier_end=5),
        eos.WarningUnit(block_id=ml, start=0, end=len(line) + 1,
                        qualifier_start=d["qualifier_start"],
                        qualifier_end=d["qualifier_start"] + len(QUALIFIER)),
        eos.WarningUnit(block_id=d["data_block"].block_id, start=0,
                        end=5, qualifier_start=0, qualifier_end=2),
    ):
        before = len(reads)
        provider = _provider([_authority(d, "b0")], reads)
        with pytest.raises(eos.EvidenceOriginalSupportError):
            _expand(
                d,
                "b0",
                ml,
                5,
                35,
                plan,
                provider,
                warning=warning,
            )
        assert provider.boundaries == ["before_read", "before_read"]
        assert (
            provider.marks[1]
            <= _exact_read_index(reads, before, len(d["raw_b"]))
        )
    # The held snapshot is unchanged.
    assert (
        {
            str(d["store_root"]): _tree(d["store_root"]),
            str(d["derived_root"]): _tree(d["derived_root"]),
            str(d["root"]): _tree(d["root"]),
        }
        == pre_trees
    )


def test_support_distant_referent_releases_interval_only(
    support_world, monkeypatch
):  # noqa: F811
    d = support_world
    pre_trees = {
        str(d["store_root"]): _tree(d["store_root"]),
        str(d["derived_root"]): _tree(d["derived_root"]),
        str(d["root"]): _tree(d["root"]),
    }
    reads = _read_trace(d["store"], monkeypatch)
    provider = _provider([_authority(d, "b3")], reads)
    # The retained link records prove the referent is not the
    # target's immediate neighbor, yet the exact retained
    # contributor rows and the accepted support relation admit it.
    assert d["link_b3"].previous_chunk_id != d["chunk_b0"].chunk_id
    unit = _expand(
        d,
        "b3",
        d["alpha_block"].block_id,
        d["world_frag"].start,
        d["world_frag"].end,
        _plan(d, d["support_b3"], neighbors=(d["chunk_b0"],),
              links=(d["link_b3"],)),
        provider,
    )

    assert provider.boundaries == ["before_read", "before_read", "before_return"]
    size = len(d["raw_b"])
    read_index = _exact_read_index(reads, 0, size)
    assert provider.marks[1] <= read_index < provider.marks[2]
    assert reads[read_index][:2] == (d["rev_b"].revision_id, size)
    # The released unit is the literal selected interval only: the
    # bound neighbor contributes nothing its accepted support
    # reference does not admit, and the distant referent's admitted
    # fragments are absent.
    assert [
        (s.block_id, s.start, s.end) for s in unit.spans
    ] == [
        (d["alpha_block"].block_id, d["world_frag"].start, d["world_frag"].end),
    ]
    assert unit.spans[0].excerpt_bytes == b"world"
    assert unit.original_bytes == b"world"
    assert unit.original_bytes.count(b"world") == 1
    assert b"world" not in d["chunk_b0"].text.encode()
    # The projection of the literal selected interval is one
    # citation-safe piece on the target row: the distant approved
    # original contribution adds no bytes the accepted support
    # reference does not admit.
    assert b"".join(x.excerpt_bytes for x in unit.excerpts) \
        == unit.original_bytes
    assert [
        (x.block_id, x.start, x.end) for x in unit.excerpts
    ] == [
        (d["alpha_block"].block_id, d["world_frag"].start,
         d["world_frag"].end),
    ]
    assert all(x.chunk_id == d["chunk_b3"].chunk_id
               for x in unit.excerpts)
    assert all(
        x.representation_id == d["rows"]["b3"]["representation_id"]
        and x.scope_sha256 == d["rows"]["b3"]["scope_sha256"]
        for x in unit.excerpts
    )
    assert unit.snapshot_id == d["final"]
    assert unit.catalog_id == d["catalog_id"]
    assert unit.chunk_id == d["chunk_b3"].chunk_id
    assert unit.representation_id == d["rows"]["b3"]["representation_id"]
    assert unit.scope_sha256 == d["rows"]["b3"]["scope_sha256"]
    assert unit.revision_id == d["rev_b"].revision_id
    assert unit.expansion_reason == REASON_EXPANSION
    assert unit.neighbor_chunk_ids == (d["chunk_b0"].chunk_id,)
    assert unit.warning_bytes is None and unit.qualifier_bytes is None
    assert unit.warning_status == "NONE"
    assert unit.authority_sha256 == se._authority_hash(
        GRANTS_OK, None, "x", d["rev_b"].revision_id, d["rows"]["b3"]["scope_sha256"]
    )
    # The held snapshot is unchanged.
    assert (
        {
            str(d["store_root"]): _tree(d["store_root"]),
            str(d["derived_root"]): _tree(d["derived_root"]),
            str(d["root"]): _tree(d["root"]),
        }
        == pre_trees
    )


def test_citation_partition_partial_overlap_and_containment():
    """The deterministic advancing cursor partition of the merged
    intervals: a legal merged interval with overlapping covering
    fragments emits disjoint citation-safe pieces with no
    duplication, a shorter contained covering fragment never
    re-emits bytes the cursor already covered, and a gap stays a
    fixed refusal."""
    from types import SimpleNamespace

    text = "012345"

    def frag(block_id, start, end):
        return p.SourceFragment(
            schema_version=1,
            kind="source",
            block_id=block_id,
            start=start,
            end=end,
            copied_text=text[start:end],
        )

    block_id = "sha256:" + "e" * 64
    block = SimpleNamespace(
        block_id=block_id,
        anchor="section:1/line:1",
        order=0,
        text=text,
        text_sha256=hashlib.sha256(text.encode()).hexdigest(),
    )
    revision_id = "sha256:" + "a" * 64
    declared = SimpleNamespace(
        revision_id=revision_id,
        source=SimpleNamespace(title="T", sha256="b" * 64),
    )
    scope = SimpleNamespace(document_id="d", version="1")

    def row(rep):
        return SimpleNamespace(
            representation_id=rep, scope_bytes=b"scope-bytes"
        )

    chunk_x_id = "sha256:" + "c" * 64
    chunk_y_id = "sha256:" + "d" * 64
    # The legal partial-overlap case: the merged interval [0,6) is
    # covered by the overlapping fragments [0,4) and [2,6) of two
    # bound chunks.
    chunk_x = SimpleNamespace(
        chunk_id=chunk_x_id,
        extraction_id="sha256:" + "1" * 64,
        fragments=(frag(block_id, 0, 4),),
    )
    chunk_y = SimpleNamespace(
        chunk_id=chunk_y_id,
        extraction_id="sha256:" + "1" * 64,
        fragments=(frag(block_id, 2, 6),),
    )
    calls = []
    pieces = eos._partition_citation_pieces(
        {block_id: [(0, 6)]},
        (chunk_x, chunk_y),
        {chunk_x_id: row("r-x"), chunk_y_id: row("r-y")},
        {chunk_x_id: scope, chunk_y_id: scope},
        {block_id: block},
        declared,
        "snap",
        "cat",
        "auth",
        lambda: calls.append(1),
    )
    assert calls  # the original deadline check surrounds the partition
    # Disjoint, contiguous, no duplication: the cursor advances
    # through the exact admitted covering row at each position.
    assert [(x.start, x.end) for x in pieces] == [(0, 4), (4, 6)]
    assert b"".join(x.excerpt_bytes for x in pieces) == text.encode()
    assert [x.chunk_id for x in pieces] == [chunk_x_id, chunk_y_id]
    assert [x.representation_id for x in pieces] == ["r-x", "r-y"]
    assert all(
        x.excerpt_sha256 == hashlib.sha256(x.excerpt_bytes).hexdigest()
        for x in pieces
    )
    assert all(x.authority_sha256 == "auth" for x in pieces)
    assert all(x.block_chars == len(text) for x in pieces)
    assert all(x.block_text_sha256 == block.text_sha256 for x in pieces)

    # The containment case: the shorter contained fragment [1,3)
    # never re-emits bytes the cursor already covered, and a shorter
    # contained covering interval sorting last no longer rejects the
    # valid coverage.
    chunk_a_id = "sha256:" + "f" * 64
    chunk_b_id = "sha256:" + "0" * 64
    chunk_a = SimpleNamespace(
        chunk_id=chunk_a_id,
        extraction_id="sha256:" + "1" * 64,
        fragments=(frag(block_id, 0, 6), frag(block_id, 1, 3)),
    )
    chunk_b = SimpleNamespace(
        chunk_id=chunk_b_id,
        extraction_id="sha256:" + "1" * 64,
        fragments=(frag(block_id, 1, 3),),
    )
    pieces = eos._partition_citation_pieces(
        {block_id: [(0, 6)]},
        (chunk_a, chunk_b),
        {chunk_a_id: row("r-a"), chunk_b_id: row("r-b")},
        {chunk_a_id: scope, chunk_b_id: scope},
        {block_id: block},
        declared,
        "snap",
        "cat",
        "auth",
        lambda: calls.append(1),
    )
    assert [(x.start, x.end) for x in pieces] == [(0, 6)]
    assert b"".join(x.excerpt_bytes for x in pieces) == text.encode()
    assert pieces[0].chunk_id == chunk_a_id

    # A gap stays a fixed refusal.
    chunk_g1 = SimpleNamespace(
        chunk_id=chunk_x_id,
        extraction_id="sha256:" + "1" * 64,
        fragments=(frag(block_id, 0, 2),),
    )
    chunk_g2 = SimpleNamespace(
        chunk_id=chunk_y_id,
        extraction_id="sha256:" + "1" * 64,
        fragments=(frag(block_id, 3, 6),),
    )
    with pytest.raises(ValueError):
        eos._partition_citation_pieces(
            {block_id: [(0, 6)]},
            (chunk_g1, chunk_g2),
            {chunk_x_id: row("r-x"), chunk_y_id: row("r-y")},
            {chunk_x_id: scope, chunk_y_id: scope},
            {block_id: block},
            declared,
            "snap",
            "cat",
            "auth",
            lambda: calls.append(1),
        )
