"""Reusable synthetic retained proof fixture
(PAR-013-RETAINED-PROOF-FIXTURE-A).

One actual retained enriched pin serves both the normal bounded
retained rerank composition and the accepted original support
expansion on the same real world: the accepted support fixture
(``test_evidence_original_support.support_world``) is reused directly
- its two genuine originals, three actual held rows, the completed
annotation owners, the staged generation-1 publication and the journals
and bundles all stay byte-untouched - and the fixture re-stages one
query-bound final publication over the identical stored matrix, bound
to the actually admitted identity of a separately controlled resident
CPU session (the FAKE synthetic worker is the only execution, no model
package or weight is loaded).  After capturing the generation-1
comparison values, the reused generation-1 pin is released before the
fixture's single active pin takes responsibility: the actual
generation-2 selection completes on the same root and the generation-2
owner acquires the expected new identity under one owner-established
absolute end, the tight remaining milliseconds of which also bound the
held catalog load and the relative query budget behind an after-query
fence, the fixture yields that exact same end, and one owned private
Unix-socket rerank worker exchange serves the bounded stage over the
exact retained catalog.

The executed stage changes the top hit relative to the fused order in
the same actual retained snapshot: the three held rows carry distinct
basis vectors against the uniform synthetic query vector, the composed
literal term of the extended original matches exactly one held row,
and the existing increasing-by-index synthetic worker scores the
bounded pair prefix positionally, so the fused second row is the
reranked top that the focused test selects with the configured count 1
while the stage admits the full bounded prefix.

The fixture yields the real stage result, the held pin and the trusted
inputs to the reviewed support entry (the exact selected hit identity,
the accepted bounded neighbor plan and the native complete warning
unit with its qualifier), plus an independent expected literal byte
and span oracle derived from the verified native records - never by
calling the product entry - and the available selected document
identities for the follow-on assembled owner proof.

The focused case demonstrates the selected top hit's exact row,
revision and immutable scope taken into the accepted support seam, the
verified source bytes of the released warning, its qualifier and the
originally absent neighbor line from the same held catalog and head
under the yielded end, and the bounded negative: a currently
disallowed contributor at the second observation returns no original
support unit before the explicit verified read as a separate bounded
attempt with its own identified end, no generated context text is
admitted as original support, and the held pin and the durable
evidence stay unchanged.  All synthetic and offline: the owned loopback session, the
cached synthetic native fixture and the approved pinned synthetic CPU
setup are the only execution, and no representative measurement,
deployed service, GPU, precision or installed-service qualification is
established.  Bounded pytest in owned scratch: wall 120s, CPU 60s,
address space 1 GiB, one thread.  Baseline NOT_RUN.  DHA NONE.
"""
import hashlib
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
import test_evidence_original_support as support_test  # noqa: E402
from test_evidence_original_support import (  # noqa: E402
    GRANTS_DENIED,
    QUALIFIER,
    REASON_EXPANSION,
    support_world,  # noqa: F401
)
import test_enriched_snapshot_query_composition as query_test  # noqa: E402
import test_rerank_normal_composition as composition_test  # noqa: E402
import test_rerank_pair_request as pair_test  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    econtext,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    select,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    canonical_map,
    digest,
    wire,
)

from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_original_support as eos,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_ranked_selection as ers,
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
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)
from slaif_raggedized_helper import (  # noqa: E402
    source_evidence as se,
)
from slaif_raggedized_helper import (  # noqa: E402
    vector_codec,
)

# The executed question: the composed literal term occurs in exactly
# one of the three held bound rows.
DOC = "na\u00efve"
HIT_START = 5
HIT_END = 35


@pytest.fixture
def retained_proof_world(support_world, tmp_path, monkeypatch):  # noqa: F811
    """The reusable retained proof fixture: one active enriched pin
    over the actual retained rerank stage and the accepted original
    support seam, with the independent byte and span oracle."""
    d = support_world
    paths, runtime, make = make_native(tmp_path)
    defs = (
        make(paths[0], "bge_body"),
        make(paths[0], "bge_representation"),
        make(paths[0], "reranker_pair"),
    )
    assert defs[2].sha256 == pair_test.ARTIFACT_SHA

    encoder, identity = query_test._session(
        dict(defs=defs, runtime=runtime), tmp_path, monkeypatch
    )
    client = transport = owner = None
    try:
        # The one query-bound re-staging over the byte-identical
        # stored matrix: the real staging stays untouched, the batch
        # and row map are re-published only with the actually admitted
        # encoder space, definition and inventory identity.
        # The generation-1 comparison values are captured first, and
        # the reused generation-1 pin is released before the
        # generation-2 owner takes responsibility: one active pin.
        held0 = d["owner"].check(deadline_ms=30000)
        first_pointer_bytes = held0.pointer.pointer_bytes
        assert first_pointer_bytes
        d["owner"].close()
        assert d["owner"].state == "CLOSED"
        # The one owner-established absolute end for the generation-2
        # acquisition, the held catalog load, the relative query
        # budget and the positive support exposure.
        end = time.monotonic() + 30.0

        def remaining_ms():
            ms = int((end - time.monotonic()) * 1000)
            assert ms > 0
            return ms

        row_map = held0.data.row_map
        batch_container_id = row_map.rows[0].batch_container_id
        manifest = json.loads(
            d["derived"].load(batch_container_id).manifest.decode("utf-8")
        )
        batch = manifest["metadata"]
        # The actual stored-order batch matrix, freshly validated
        # against the stored metadata; re-encoded byte-identical.
        stored = bs.load(d["derived"], batch_container_id, wire(batch))
        assert stored.container_id == batch_container_id
        actual = vector_codec.encode(stored.matrix, bs.POLICY)
        assert actual.container_sha256 == batch["vector_container_sha256"]
        assert actual.payload_sha256 == batch["vector_payload_sha256"]
        batch["dependencies"].update(
            space_id=identity["space"],
            definition_fingerprint=identity["definition"][7:],
            inventory_id=identity["inv"].inventory_id,
        )
        metadata = wire(batch)
        batch_id = bs.publish(d["derived"], metadata, actual.container)
        mapped = [
            replace(
                row,
                batch_container_id=batch_id,
                batch_metadata_sha256=digest(metadata),
            )
            for row in row_map.rows
        ]
        header = dict(
            space_id=identity["space"],
            definition_fingerprint=identity["definition"],
            representation_policy_fingerprint=(
                row_map.representation_policy_fingerprint
            ),
            chunk_policy_fingerprint=row_map.chunk_policy_fingerprint,
            normalization_policy_id=row_map.normalization_policy_id,
        )
        map_bytes = canonical_map(header, mapped)
        context = econtext(
            space_id=identity["space"],
            definition_fingerprint=identity["definition"],
            query_policy_fingerprint=identity["policy"],
            query_execution_fingerprint=identity["execution"],
        )
        ids = tuple(sorted({r.bundle_container_id for r in row_map.rows}))
        staged = bfb.build_enriched(
            d["store"],
            d["derived"],
            map_bytes,
            ids,
            (),
            context,
            owners=d["owners"],
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
        )
        final2 = final_id_of(staged.core_bytes)
        assert final2 != d["final"]
        published = publish(d, d["root"], staged.core_bytes, staged.files,
                            owners=d["owners"])
        assert published.created and published.snapshot_id == final2
        second = select(d, d["root"], final2, first_pointer_bytes,
                        owners=d["owners"])
        assert second.pointer.generation == 2

        # The fixture's single active pin on the expected new
        # identity, under its owner-established absolute end.
        observation = [v2.POLICY]
        owner = pin.PinOwner()
        held = owner._acquire_expected_enriched_selected_data(
            d["store"],
            d["derived"],
            str(d["root"]),
            final2,
            2,
            end=end,
            owners=d["owners"],
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: observation[0],
        )
        assert owner.state == "ACTIVE"
        assert held.pointer.generation == 2
        assert held.pointer.snapshot_id == final2

        held_catalog = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(d["root"]),
            deadline_ms=remaining_ms(),
        )
        # The retained row identities are the accepted fixture's,
        # served by the new publication from the same held order.
        row_index = {
            json.loads(r.declaration_bytes)["chunk_id"]: i
            for i, r in enumerate(held_catalog.rows)
        }
        rows = {}
        for name, chunk, revision, document in (
            ("a", d["chunk_a"], d["rev_a"], "a"),
            ("b0", d["chunk_b0"], d["rev_b"], "x"),
            ("b3", d["chunk_b3"], d["rev_b"], "x"),
        ):
            i = row_index[chunk.chunk_id]
            row = held_catalog.rows[i]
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
        assert rows == d["rows"]

        # The controlled private socket rerank worker over the same
        # admitted native definition and runtime.
        (troot, collaborator, transport, client, composition) = (
            composition_test._transport_setup(tmp_path, defs[2], runtime)
        )
        provider = query_test._provider([query_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(d["root"]), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=remaining_ms(),
            pair_cap=2, composition=composition,
        )
        assert time.monotonic() < end
        assert provider.boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_pair_exposure",
            "before_dispatch",
            "before_return",
        ]
        assert (result.query.snapshot_id, result.query.generation) == (
            final2, 2)
        fusion = result.query.hybrid.fusion.hits
        assert result.query.hybrid.fusion.catalog_id == (
            held_catalog.catalog_id)
        assert result.stage.kind == ordering.KIND_RERANKED
        # The executed stage changes the top hit relative to the
        # fused order in the same actual retained snapshot: the fused
        # order is the actual retained order (the dense tie on the
        # uniform synthetic query resolves by chunk identity, the
        # composed literal term ranks the extended row first
        # lexically), and the increasing-by-index worker scores the
        # fused second row above the fused top.
        assert [h.chunk_id for h in fusion] == [
            d["chunk_a"].chunk_id, d["chunk_b0"].chunk_id
        ]
        assert [
            (row.hit.chunk_id, row.rerank_score)
            for row in result.stage.hits
        ] == [
            (d["chunk_b0"].chunk_id, 0.5),
            (d["chunk_a"].chunk_id, 0.25),
        ]
        top = result.stage.hits[0].hit
        assert top is fusion[1] and top is not fusion[0]
        assert (
            top.ordinal,
            top.revision_id,
            hashlib.sha256(top.scope_bytes).hexdigest(),
            top.chunk_id,
            top.representation_id,
        ) == (
            rows["b0"]["ordinal"],
            rows["b0"]["revision_id"],
            rows["b0"]["scope_sha256"],
            d["chunk_b0"].chunk_id,
            rows["b0"]["representation_id"],
        )

        # The trusted inputs to the reviewed support entry, taken
        # from the same native stage result.
        hit = se.OriginalHit(
            top.ordinal,
            top.revision_id,
            hashlib.sha256(top.scope_bytes).hexdigest(),
            top.chunk_id,
            top.representation_id,
            d["ml_block"].block_id,
            HIT_START,
            HIT_END,
        )
        plan = eos.SupportPlan(
            support=d["support_b"],
            neighbors=(d["chunk_b3"],),
            links=(d["link_b0"],),
            expansion_reason=REASON_EXPANSION,
        )
        line = d["ml_block"].text
        warning = eos.WarningUnit(
            block_id=d["ml_block"].block_id,
            start=0,
            end=len(line),
            qualifier_start=d["qualifier_start"],
            qualifier_end=d["qualifier_start"] + len(QUALIFIER),
        )
        # The independent oracle: the expected literal bytes and
        # spans derived from the verified native records, never by
        # calling the product entry.
        oracle = dict(
            selected_bytes=line[HIT_START:HIT_END].encode(),
            warning_bytes=line.encode(),
            qualifier_bytes=QUALIFIER.encode(),
            neighbor_bytes=d["alpha_block"].text[
                d["alpha_start"]: d["alpha_end"]
            ].encode(),
            original_bytes=line.encode()
            + d["alpha_block"].text[d["alpha_start"]: d["alpha_end"]].encode(),
            spans=[
                (d["ml_block"].block_id, d["ml_block"].anchor,
                 0, len(line)),
                (d["alpha_block"].block_id, d["alpha_block"].anchor,
                 d["alpha_start"], d["alpha_end"]),
            ],
        )
        stage_identities = []
        for row in result.stage.hits:
            h = row.hit
            scope = json.loads(h.scope_bytes)
            stage_identities.append(dict(
                ordinal=h.ordinal,
                partition_id=h.partition_id,
                chunk_id=h.chunk_id,
                revision_id=h.revision_id,
                representation_id=h.representation_id,
                scope_sha256=hashlib.sha256(h.scope_bytes).hexdigest(),
                document_id=scope["document_id"],
                scope_revision_id=scope["revision_id"],
                chunk_sha256=hashlib.sha256(h.original_chunk_bytes).hexdigest(),
            ))
        yield dict(
            world=d,
            root=d["root"],
            final=final2,
            end=end,
            owner=owner,
            held=held,
            catalog_id=held_catalog.catalog_id,
            rows=rows,
            encoder=encoder,
            troot=troot,
            collaborator=collaborator,
            transport=transport,
            client=client,
            composition=composition,
            result=result,
            top=top,
            hit=hit,
            plan=plan,
            warning=warning,
            oracle=oracle,
            stage_identities=stage_identities,
            annotation_owner=d["owners_by_name"]["b0"],
        )
    finally:
        if client is not None:
            client.close()
        if transport is not None:
            transport.close()
        if owner is not None and owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_retained_stage_top_hit_admits_the_original_support_seam(
    retained_proof_world, monkeypatch
):  # noqa: F811
    f = retained_proof_world
    d = f["world"]
    pre_trees = {
        str(d["store_root"]): support_test._tree(d["store_root"]),
        str(d["derived_root"]): support_test._tree(d["derived_root"]),
        str(d["root"]): support_test._tree(d["root"]),
    }

    # The configured count 1 selects the bounded prefix of the stage
    # while the stage admits the full bounded prefix: the executed
    # reranked top is the selected hit, not the fused top.
    selected = ers.select_ranked_evidence(f["result"], count=1)
    assert selected.kind == ers.KIND_SELECTED
    assert selected.stage_kind == ordering.KIND_RERANKED
    assert selected.reason is None
    assert len(f["result"].stage.hits) == 2
    assert len(selected.hits) == 1
    assert selected.hits[0] is f["top"]
    assert selected.hits[0] is not f["result"].query.hybrid.fusion.hits[0]

    # The selected top hit takes the exact row, revision and
    # immutable scope it needs into the accepted support seam.
    b0 = f["rows"]["b0"]
    assert (
        selected.hits[0].ordinal,
        selected.hits[0].revision_id,
        hashlib.sha256(selected.hits[0].scope_bytes).hexdigest(),
        selected.hits[0].chunk_id,
        selected.hits[0].representation_id,
    ) == (
        b0["ordinal"],
        b0["revision_id"],
        b0["scope_sha256"],
        d["chunk_b0"].chunk_id,
        b0["representation_id"],
    )

    # The accepted support seam releases the verified source bytes
    # for the warning and its exception and the originally absent
    # neighbor support, from the same held catalog and head.
    line = d["ml_block"].text
    oracle = f["oracle"]
    size = len(d["raw_b"])
    reads = support_test._read_trace(d["store"], monkeypatch)
    authority = support_test._authority(dict(rows=f["rows"]), "b0")
    provider = support_test._provider([authority], reads)
    unit = eos.expand_retained_original_support(
        d["store"],
        d["derived"],
        str(f["root"]),
        f["owner"],
        f["hit"],
        f["plan"],
        provider,
        end=f["end"],
        annotation_owner=f["annotation_owner"],
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        warning=f["warning"],
    )
    assert provider.boundaries == ["before_read", "before_read",
                                   "before_return"]
    for admission in provider.admissions:
        assert admission == se.ExcerptAdmission(
            f["final"], f["held"].pointer.core_sha256
        )
    # The exact one explicit verified read of the concrete admitted
    # original revision at the exact declared source size, between
    # the second observation and the release observation.
    read_index = support_test._exact_read_index(reads, 0, size)
    assert read_index is not None
    assert provider.marks[1] <= read_index < provider.marks[2]
    assert reads[read_index] == (
        d["rev_b"].revision_id, d["rev_b"].source.size, se.verify_original_read.__code__,
    )
    # The released spans and the literal retained original bytes
    # against the independent oracle.
    assert [(s.block_id, s.anchor, s.start, s.end) for s in unit.spans
            ] == oracle["spans"]
    assert unit.spans[0].excerpt_bytes == oracle["warning_bytes"]
    assert unit.spans[1].excerpt_bytes == oracle["neighbor_bytes"]
    assert unit.original_bytes == oracle["original_bytes"]
    assert oracle["selected_bytes"] in unit.original_bytes
    assert unit.original_bytes.count(oracle["warning_bytes"]) == 1
    # The originally absent neighbor line, independently asserted:
    # released exactly once, absent from the target chunk text.
    assert unit.original_bytes.count(b"world") == 1
    assert b"world" not in d["chunk_b0"].text.encode()
    assert d["raw_b"].endswith(b"world")
    assert d["raw_b"].count(line.encode()) == 1
    assert d["raw_b"].count(QUALIFIER.encode()) == 1
    # The literal final line inside the released neighbor span.
    assert unit.spans[1].start <= d["world_frag"].start
    assert d["world_frag"].end <= unit.spans[1].end
    # The warning is released complete with its matching qualifier
    # and recorded reason.
    assert unit.warning_status == "RELEASED"
    assert unit.warning_reason == eos.WARNING_REASON
    assert unit.warning_bytes == oracle["warning_bytes"]
    assert unit.qualifier_bytes == oracle["qualifier_bytes"]
    # The citation projection preserves the unit's source bytes with
    # each original byte exactly once.
    assert b"".join(x.excerpt_bytes for x in unit.excerpts
                    ) == unit.original_bytes
    ml_pieces = [x for x in unit.excerpts
                 if x.block_id == d["ml_block"].block_id]
    alpha_pieces = [x for x in unit.excerpts
                    if x.block_id == d["alpha_block"].block_id]
    assert [(x.start, x.end) for x in ml_pieces] == [(0, len(line))]
    assert [(x.start, x.end) for x in alpha_pieces] == [
        (fr.start, fr.end) for fr in d["b3_alpha_frags"]
    ]
    # No generated context text serves as original support.
    for bound in f["held"].data.partitions[0].bound_rows:
        assert bound.rendered_text.encode() not in unit.original_bytes
    assert b"fixture" not in unit.original_bytes
    # The held snapshot, retained catalog and exact revision
    # identities are preserved in the released unit.
    assert unit.snapshot_id == f["final"]
    assert unit.catalog_id == f["catalog_id"]
    assert unit.chunk_id == d["chunk_b0"].chunk_id
    assert unit.representation_id == b0["representation_id"]
    assert unit.scope_sha256 == b0["scope_sha256"]
    assert unit.scope.revision_id == d["rev_b"].revision_id
    assert unit.scope.document_id == "x"
    assert unit.revision_id == d["rev_b"].revision_id
    assert unit.document_id == "x"
    assert unit.version == "1"
    assert unit.title == "Caf\u00e9 Titre"
    assert unit.source_sha256 == d["rev_b"].source.sha256
    assert unit.original_bytes_sha256 == hashlib.sha256(
        unit.original_bytes
    ).hexdigest()
    assert unit.expansion_reason == REASON_EXPANSION
    assert unit.neighbor_chunk_ids == (d["chunk_b3"].chunk_id,)
    assert (unit.authorization_status, unit.qualification) == (
        "SUPPLIED_SCOPE_CHECKS_ONLY", "NOT_QUALIFIED")
    # The available selected document identities, top and tail.
    assert f["stage_identities"][0] == dict(
        ordinal=b0["ordinal"],
        partition_id=f["top"].partition_id,
        chunk_id=d["chunk_b0"].chunk_id,
        revision_id=b0["revision_id"],
        representation_id=b0["representation_id"],
        scope_sha256=b0["scope_sha256"],
        document_id="x",
        scope_revision_id=d["rev_b"].revision_id,
        chunk_sha256=hashlib.sha256(f["top"].original_chunk_bytes
                                    ).hexdigest(),
    )
    tail = f["stage_identities"][1]
    a = f["rows"]["a"]
    assert (
        tail["ordinal"],
        tail["chunk_id"],
        tail["revision_id"],
        tail["scope_sha256"],
        tail["representation_id"],
        tail["document_id"],
    ) == (
        a["ordinal"],
        d["chunk_a"].chunk_id,
        a["revision_id"],
        a["scope_sha256"],
        a["representation_id"],
        "a",
    )
    assert tail["scope_revision_id"] == d["rev_a"].revision_id

    # A currently disallowed contributor in the same fixture returns
    # no original support unit: the refusal lands at the second
    # observation, before the explicit verified read.  The
    # deterministic negative check is a separate bounded attempt with
    # its own identified end.
    denied_end = time.monotonic() + 30.0
    before = len(reads)
    denied = support_test._provider(
        [
            support_test._authority(dict(rows=f["rows"]), "b0"),
            support_test._authority(
                dict(rows=f["rows"]), "b0", grants=GRANTS_DENIED
            ),
        ],
        reads,
    )
    with pytest.raises(eos.EvidenceOriginalSupportError):
        eos.expand_retained_original_support(
            d["store"],
            d["derived"],
            str(f["root"]),
            f["owner"],
            f["hit"],
            f["plan"],
            denied,
            end=denied_end,
            annotation_owner=f["annotation_owner"],
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
            warning=f["warning"],
        )
    assert denied.boundaries == ["before_read", "before_read"]
    assert support_test._exact_read_index(reads, before, size) is None

    # The held pin and the durable evidence are unchanged.
    assert f["owner"].check(deadline_ms=30000) == f["held"]
    assert {
        str(d["store_root"]): support_test._tree(d["store_root"]),
        str(d["derived_root"]): support_test._tree(d["derived_root"]),
        str(d["root"]): support_test._tree(d["root"]),
    } == pre_trees
