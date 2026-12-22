"""Fixed original-source check over paired verified catalogs
(OAP PAR-011-COMPARISON-SOURCE-BINDING-A).

One module-private check is exercised over two already freshly loaded
catalogs admitted by the snapshot path and supplied by their verified
owners.  The actual paired native-backed raw stand-ins from the donor
establish the equal-source case with distinct catalog IDs under
independently retained pins; a second original-backed source over the
same existing fixture infrastructure establishes a genuine divergence
with the fixed refusal.  Nominal catalogs (constructible without owner
admission) witness the variant-neutral bounded projection, the chunk
multiplicity enforcement and the content-free refusal boundary.  The
stand-ins prove only the shared original-side invariant: no variant
eligibility, no experiment/dataset agreement, no metrics, no pair
selection transaction and no current-runtime relevance result.

Offline synthetic and owned only: the authorized native fixture
packages are read, never written; every store and root is private
scratch.  No representative measurement, comparison admission,
publication eligibility, renderer ownership or measured quality is
conferred.
"""
import hashlib
import json
import re
from dataclasses import asdict

import numpy as np
import pytest

from test_enrichment_paired_source_witness import paired
from test_native_tokenizers import make_native
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401
from test_raw_snapshot_files_composition import complete
from test_raw_snapshot_publication_composition import fixture  # noqa: F401
from test_raw_snapshot_rows import enc
from test_raw_snapshot_source_rows_composition import actual  # noqa: F401
from test_retrieval_representation_composition import make_bundle
from test_structured_text_composition import create_store
from slaif_raggedized_helper import contextual_comparison as comparison
from slaif_raggedized_helper import derived_store, embedding_batch_store as bs
from slaif_raggedized_helper import embedding_vectors, ingestion_store
from slaif_raggedized_helper import raw_snapshot_catalog as catalog
from slaif_raggedized_helper import raw_snapshot_pin as pin
from slaif_raggedized_helper import raw_snapshot_publication as publication
from slaif_raggedized_helper import raw_snapshot_selection as selection
from slaif_raggedized_helper import retrieval_representation as rr, schema, vector_codec

_TEXT_A = '# Heading\n\n' + 'alpha beta gamma delta. ' * 600
_TEXT_C = '# Heading\n\n' + 'epsilon zeta eta theta. ' * 600


def _source_group(originals, revisions, defs, runtime, derived):
    """The existing fixture infrastructure for one owned source lineage."""
    metadata, members, _, built = make_bundle(originals, revisions[2], defs, runtime)
    bundle_id = ingestion_store.publish(originals, derived, metadata, members)
    bundle = ingestion_store.load(originals, derived, bundle_id)
    chunks = sorted(built.chunks, key=lambda c: c.chunk_id)[:3]
    assert len(chunks) == 3
    reps = rr.build_many(originals, metadata, members, [c.chunk_id for c in chunks],
                         defs[1], runtime)
    scope = bundle.scope.model_dump(mode='json')
    partition = schema.fingerprint(dict(schema=1, corpus=scope['corpus'],
                                        version=scope['version'], labels=scope['labels']))
    scope_hash = schema.fingerprint(dict(kind='embedding-source-scope-v1',
                                         scope=scope))[7:]
    policy_hash = schema.fingerprint(dict(kind='embedding-representation-policy-v1',
        policy=asdict(rr.Policy()), batch_policy=asdict(rr.BatchPolicy())))[7:]
    deps = dict(space_id='a' * 64, inventory_id='b' * 64,
                definition_fingerprint='c' * 64, execution_fingerprint='d' * 64,
                tokenizer_sha256=defs[1].sha256,
                representation_policy_fingerprint=policy_hash,
                normalization_policy_id=embedding_vectors.POLICY_ID)
    group_rows = []
    for indexes in ((1, 0), (2,)):
        matrix = np.zeros((len(indexes), 1024), dtype='<f4')
        for pos, index in enumerate(indexes):
            matrix[pos, index] = 1
        enc = vector_codec.encode(matrix, bs.POLICY)
        records = [dict(chunk_id=reps[i].chunk_id, revision_id=reps[i].revision_id,
                        extraction_id=reps[i].extraction_id,
                        representation_id=reps[i].representation_id,
                        rendered_sha256=reps[i].rendered_sha256,
                        source_scope_sha256=scope_hash,
                        input_sha256=reps[i].count.input_sha256,
                        token_count=reps[i].count.count) for i in indexes]
        batch_obj = dict(schema=1, kind='embedding-batch-v1', dependencies=deps,
                         rows=records,
                         vector_container_sha256=enc.container_sha256,
                         vector_payload_sha256=enc.payload_sha256,
                         codec_policy_fingerprint=bs.POLICY.fingerprint())
        batch_metadata = json.dumps(batch_obj, sort_keys=True, separators=(',', ':'),
                                    ensure_ascii=False).encode()
        batch_id = bs.publish(derived, batch_metadata, enc.container)
        for position, index in enumerate(indexes):
            group_rows.append(dict(records[position], partition_id=partition,
                bundle_container_id=bundle_id,
                bundle_metadata_sha256=hashlib.sha256(bundle.metadata_json).hexdigest(),
                batch_container_id=batch_id,
                batch_metadata_sha256=hashlib.sha256(batch_metadata).hexdigest(),
                batch_row=position,
                execution_fingerprint=deps['execution_fingerprint']))
    group_rows.sort(key=lambda x: (x['partition_id'], x['chunk_id'],
                                   x['representation_id']))
    for i, row in enumerate(group_rows):
        row.update(ordinal=i, partition_row=i)
    mapping = dict(schema=1, kind='slaif-raw-row-map-v1', space_id=deps['space_id'],
                   definition_fingerprint='sha256:' + deps['definition_fingerprint'],
                   representation_policy_fingerprint=policy_hash,
                   chunk_policy_fingerprint=chunks[0].policy_id[7:],
                   normalization_policy_id=deps['normalization_policy_id'],
                   rows=group_rows)
    return originals, derived, mapping, bundle_id, group_rows[0]['batch_container_id'], reps


@pytest.fixture
def different_source(tmp_path):
    """The same existing fixture infrastructure over a second original
    document, so the verified lineage identities genuinely diverge."""
    base = tmp_path / 'alt'
    (base / 'native').mkdir(parents=True)
    (base / 'src').mkdir()
    paths, runtime, make = make_native(base / 'native')
    defs = (make(paths[0], 'bge_body'), make(paths[0], 'bge_representation'),
            make(paths[1], 'reranker_pair'))
    originals, revisions = create_store(base / 'src', _TEXT_C)
    derived = derived_store.Store(base / 'src' / 'store')
    try:
        yield _source_group(originals, revisions, defs, runtime, derived)
    finally:
        derived.close()
        originals.close()


def test_equal_source_pair_establishes_common_content_id_under_independent_pins(
        actual, tmp_path):  # noqa: F811
    (originals, derived, root_a, root_b, base_core, core_a, core_b, files,
     snap_a, snap_b, sel_a, sel_b) = paired(actual, tmp_path)
    assert sel_a.pointer.snapshot_id == snap_a.snapshot_id
    assert sel_b.pointer.snapshot_id == snap_b.snapshot_id
    owner_a = pin.PinOwner()
    owner_b = pin.PinOwner()
    held_a = owner_a.acquire_selected_data(originals, derived, root_a)
    try:
        held_b = owner_b.acquire_selected_data(originals, derived, root_b)
        assert held_a.data.snapshot_id == snap_a.snapshot_id
        assert held_b.data.snapshot_id == snap_b.snapshot_id
        cat_a = catalog.load_catalog(originals, derived, root_a, snap_a.snapshot_id)
        cat_b = catalog.load_catalog(originals, derived, root_b, snap_b.snapshot_id)
        # Distinct catalog and snapshot identities over the same verified
        # source lineage: the whole catalog is explicitly not the
        # invariant, and no caller-declared identifier is compared.
        assert cat_a.catalog_id != cat_b.catalog_id
        assert cat_a.snapshot_id != cat_b.snapshot_id
        assert cat_a.core_bytes != cat_b.core_bytes
        assert cat_a != cat_b
        common_id = comparison._common_source_identity(cat_a, cat_b)
        assert comparison._common_source_identity(cat_b, cat_a) == common_id
        assert re.fullmatch(r'sha256:[0-9a-f]{64}', common_id) is not None
        # Selection generation stays per artifact: no pair selection
        # transaction was performed.
        assert selection.read_selected_data(originals, derived,
                                            root_a).pointer == sel_a.pointer
        assert selection.read_selected_data(originals, derived,
                                            root_b).pointer == sel_b.pointer
    finally:
        owner_a.close()
        owner_b.close()
    assert owner_a.state == 'CLOSED' and owner_b.state == 'CLOSED'
    print('phases=equal_source:1,common_id:1,independent_pins:1')


def test_genuine_source_divergence_refuses_and_releases_both_pins(
        actual, different_source, tmp_path):  # noqa: F811
    (originals, derived, root_a, root_b, base_core, core_a, core_b, files,
     snap_a, snap_b, sel_a, sel_b) = paired(actual, tmp_path)
    (alt_originals, alt_derived, alt_mapping, alt_bundle, _, _) = different_source
    alt_core, alt_files = complete(alt_originals, alt_derived, alt_mapping,
                                   (alt_bundle,))
    root_c = tmp_path / 'variant-c'
    root_c.mkdir(mode=0o700)
    snap_c = publication.publish_directory(alt_originals, alt_derived, str(root_c),
                                           enc(alt_core), alt_files)
    sel_c = selection.compare_and_select_data(alt_originals, alt_derived, str(root_c),
                                              snap_c.snapshot_id, None)
    assert sel_c.pointer.snapshot_id == snap_c.snapshot_id
    # The compared divergent snapshots are pinned with their respective
    # original and derived stores; nested contexts give failure-safe
    # closure of both owners.
    owner_a = pin.PinOwner()
    owner_c = pin.PinOwner()
    with owner_a:
        held_a = owner_a.acquire_selected_data(originals, derived, root_a)
        assert held_a.data.snapshot_id == snap_a.snapshot_id
        with owner_c:
            held_c = owner_c.acquire_selected_data(alt_originals, alt_derived,
                                                   str(root_c))
            assert held_c.data.snapshot_id == snap_c.snapshot_id
            # Both compared catalog identities are loaded while their
            # respective owners are held and verified against the actual
            # retained snapshots.
            cat_a = catalog.load_catalog(originals, derived, root_a,
                                         snap_a.snapshot_id)
            cat_c = catalog.load_catalog(alt_originals, alt_derived, str(root_c),
                                         snap_c.snapshot_id)
            assert cat_a.snapshot_id == held_a.data.snapshot_id
            assert cat_c.snapshot_id == held_c.data.snapshot_id
            assert owner_a.check() == held_a
            assert owner_c.check() == held_c
            # A genuine original-backed source divergence: the verified
            # original-side structures actually differ.
            assert cat_a.revisions != cat_c.revisions
            assert cat_a.blocks != cat_c.blocks
            assert ({r.chunk_bytes for r in cat_a.rows}
                    & {r.chunk_bytes for r in cat_c.rows}) == set()
            # The fixed refusal fires while both owners are held.
            with pytest.raises(comparison.ComparisonError) as caught:
                comparison._common_source_identity(cat_a, cat_c)
            assert caught.value.args == ('comparison source identity refused',)
    # Both owners are released after the fixed refusal; selection
    # generation stays per artifact and no pair selection transaction
    # was performed.
    assert owner_a.state == 'CLOSED' and owner_c.state == 'CLOSED'
    assert selection.read_selected_data(originals, derived,
                                        root_a).pointer == sel_a.pointer
    assert selection.read_selected_data(originals, derived,
                                        root_b).pointer == sel_b.pointer
    print('phases=source_divergence:1,fixed_refusal:1,both_released:1')


def test_variant_neutral_projection_across_representation_field(actual, tmp_path):  # noqa: F811
    (originals, derived, root_a, root_b, base_core, core_a, core_b, files,
     snap_a, snap_b, sel_a, sel_b) = paired(actual, tmp_path)
    cat_a = catalog.load_catalog(originals, derived, root_a, snap_a.snapshot_id)
    cat_b = catalog.load_catalog(originals, derived, root_b, snap_b.snapshot_id)
    common_ab = comparison._common_source_identity(cat_a, cat_b)
    # A nominal catalog with the same verified original-side content but
    # a non-raw representation field: the bounded projection is
    # variant-neutral, so the same common content ID is established.
    obj = json.loads(core_a)
    obj['representation'] = 'enriched'
    enriched_core = json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()
    nominal = catalog.Catalog(cat_a.snapshot_id, enriched_core, cat_a.row_map_bytes,
                              cat_a.revisions, cat_a.dependencies, cat_a.blocks,
                              cat_a.rows, cat_a.catalog_id)
    assert comparison._common_source_identity(cat_a, nominal) == common_ab
    assert comparison._common_source_identity(nominal, cat_b) == common_ab
    print('phases=variant_neutral:1,nominal_catalog:1')


def test_chunk_multiplicity_divergence_refuses(actual, tmp_path):  # noqa: F811
    (originals, derived, root_a, root_b, base_core, core_a, core_b, files,
     snap_a, snap_b, sel_a, sel_b) = paired(actual, tmp_path)
    cat_a = catalog.load_catalog(originals, derived, root_a, snap_a.snapshot_id)
    # A nominal catalog with one verified row repeated: the original
    # chunk multiplicity diverges and the fixed refusal applies.
    doubled = catalog.Catalog(cat_a.snapshot_id, cat_a.core_bytes,
                              cat_a.row_map_bytes, cat_a.revisions,
                              cat_a.dependencies, cat_a.blocks,
                              cat_a.rows + (cat_a.rows[0],), cat_a.catalog_id)
    with pytest.raises(comparison.ComparisonError) as caught:
        comparison._common_source_identity(cat_a, doubled)
    assert caught.value.args == ('comparison source identity refused',)
    print('phases=multiplicity_divergence:1,fixed_refusal:1')


def test_unverified_structure_refuses_content_free(actual, tmp_path):  # noqa: F811
    (originals, derived, root_a, root_b, base_core, core_a, core_b, files,
     snap_a, snap_b, sel_a, sel_b) = paired(actual, tmp_path)
    cat_a = catalog.load_catalog(originals, derived, root_a, snap_a.snapshot_id)
    for bad in (None, 'catalog', object(), 42):
        with pytest.raises(comparison.ComparisonError):
            comparison._common_source_identity(bad, cat_a)
    # A nominal catalog whose admitted core is not canonical is refused
    # by the bounded projection, as is a core without the membership
    # projection.
    non_canonical = catalog.Catalog(cat_a.snapshot_id, cat_a.core_bytes + b' ',
                                    cat_a.row_map_bytes, cat_a.revisions,
                                    cat_a.dependencies, cat_a.blocks,
                                    cat_a.rows, cat_a.catalog_id)
    with pytest.raises(comparison.ComparisonError):
        comparison._common_source_identity(cat_a, non_canonical)
    bare_core = json.dumps({}, sort_keys=True, separators=(',', ':')).encode()
    bare = catalog.Catalog(cat_a.snapshot_id, bare_core, cat_a.row_map_bytes,
                           cat_a.revisions, cat_a.dependencies, cat_a.blocks,
                           cat_a.rows, cat_a.catalog_id)
    with pytest.raises(comparison.ComparisonError):
        comparison._common_source_identity(cat_a, bare)
    print('phases=refusal_boundary:3')
