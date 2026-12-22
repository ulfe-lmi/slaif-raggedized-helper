"""Genuine raw-versus-enriched pair for the fixed 011 comparison
(OAP PAR-011-REAL-COMPARISON-PAIR-A).

Two actual original-backed families are physically finalized on
separate immutable directories from the qualified expected-generation
selection setup (the genuine two originals, the owned loopback
journeys and the distinct raw representation-policy fingerprint): the
exact existing raw build path (``raw_snapshot`` over the owned bundles
and ``publish_directory``) and the final enriched publication
(``build_enriched`` and ``publish_enriched_directory``).  Both cores
carry one matching query space, model definition, execution and
query-policy declaration.  The witness opens each side through the
fixed family loader and proves:

- the exact original, scope, chunk and query correspondence: the
  witness independently derives the matching revisions, extraction,
  source and chunk bytes from the actual original store and verifies
  the common checked source identity (the module-private fixed check,
  allowing the exact enriched catalog carrier at its private
  structural boundary);
- the accepted representation, manifest and catalog identities differ,
  a genuine accepted annotation changes the indexed rendered text, and
  the actual final validation fingerprint is bound on the enriched
  side;
- a caller-supplied label, catalog object or digest alone supplies no
  comparative authority: the declared identifiers are never compared;
- actual changed-source and changed-chunk-policy controls refuse with
  the existing content-free boundary;
- a genuine original without an enriched row keeps its own separate
  catalog closure witness over the final enriched publication;
- the matched eligible cohort is recorded by the reusable fixture so
  no result generalizes from an unmatched candidate population.

No retrieval measurement: the actual pinned ranking route remains a
separate dependency.  All synthetic and offline: the owned 127.0.0.1
loopback and the cached synthetic native fixture are the only
execution.  DHA NONE.
"""

import dataclasses
import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_enriched_snapshot_catalog_composition import call  # noqa: E402
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    _build,
    _ids,
    _third_original,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402, F401
    dual,
    enc,
    publish,
    raw_snapshot,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DEFINITION_FINGERPRINT,
    SPACE_ID,
)
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401, E402
from test_raw_snapshot_rows import h  # noqa: E402
from slaif_raggedized_helper import chunking  # noqa: E402
from slaif_raggedized_helper import contextual_comparison as comparison  # noqa: E402
from slaif_raggedized_helper import ingestion_store  # noqa: E402
from slaif_raggedized_helper import native_chunking as nc  # noqa: E402
from slaif_raggedized_helper import provenance_records as p  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_catalog as catalog  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_publication as publication  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_rows as rrs  # noqa: E402
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402
from slaif_raggedized_helper import schema  # noqa: E402

_REFUSAL = ("comparison source identity refused",)


def _json(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def _row_key(row):
    decl = json.loads(row.declaration_bytes)
    return (decl["revision_id"], decl["extraction_id"], decl["chunk_id"])


def _matched(raw, enriched):
    """The recorded matched eligible cohort: the ordered 1:1 binding of
    the raw rows to the enriched rows keyed by the exact admitted
    (revision, extraction, chunk) identity."""
    raw_by_key = {_row_key(row): row for row in raw.rows}
    assert len(raw_by_key) == len(raw.rows)
    binding = []
    for row in enriched.rows:
        key = _row_key(row)
        assert key in raw_by_key
        binding.append((key, raw_by_key[key], row))
    assert {key for key, _, _ in binding} == set(raw_by_key)
    return tuple(binding)


@pytest.fixture
def real_pair(dual, tmp_path):  # noqa: F811
    """The reusable genuine pair: separate directories, intact original
    stores, finished variants and the recorded matched eligible
    cohort."""
    d = dual
    raw_root = tmp_path / "raw"
    enriched_root = tmp_path / "enriched"
    raw_root.mkdir(mode=0o700)
    enriched_root.mkdir(mode=0o700)
    # The exact existing raw build path over the owned bundles, with
    # the selection lane's distinct raw representation-policy
    # fingerprint.
    raw_core, raw_files = raw_snapshot(d)
    ids = tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}))
    staged = _build(d, ids)
    # One matching query space, model definition, execution and
    # query-policy declaration on both cores.
    raw_candidate = json.loads(raw_core)
    staged_embedding = json.loads(staged.core_bytes)["embedding"]
    for key in ("query_policy_fingerprint", "query_execution_fingerprint"):
        raw_candidate["embedding"][key] = staged_embedding[key]
    raw_core = enc(raw_candidate)
    raw_pub = publication.publish_directory(
        d["store"], d["derived"], str(raw_root), raw_core, raw_files
    )
    enriched_pub = publish(d, enriched_root, staged.core_bytes, staged.files)
    raw = catalog.load_catalog(d["store"], d["derived"], str(raw_root), raw_pub.snapshot_id)
    enriched = call(d, enriched_root, enriched_pub.snapshot_id)
    return dict(
        d=d,
        raw_root=raw_root,
        enriched_root=enriched_root,
        raw=raw,
        enriched=enriched,
        raw_core=raw_core,
        staged=staged,
        matched=_matched(raw, enriched),
    )


@pytest.fixture
def closure(real_pair, tmp_path):
    """The separate catalog closure witness: one genuine original with
    no enriched row over the final enriched publication."""
    d = real_pair["d"]
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    root = tmp_path / "closure"
    root.mkdir(mode=0o700)
    published = publish(d, root, staged.core_bytes, staged.files)
    loaded = call(d, root, published.snapshot_id)
    return dict(
        d=d,
        rev_e=rev_e,
        bundle_e_id=bundle_e_id,
        staged=staged,
        root=root,
        snapshot_id=published.snapshot_id,
        loaded=loaded,
    )


def test_real_pair_establishes_common_source_identity(real_pair):
    d = real_pair["d"]
    raw, enriched = real_pair["raw"], real_pair["enriched"]
    # Fixed family loaders: the exact family carriers with distinct
    # manifest and catalog identities over the same verified sources.
    assert type(raw) is catalog.Catalog
    assert type(enriched) is catalog.EnrichedCatalog
    assert raw.snapshot_id != enriched.snapshot_id
    assert raw.catalog_id != enriched.catalog_id
    assert raw.core_bytes != enriched.core_bytes
    # The common checked source identity: the fixed module-private
    # check, ordered both ways, cross-checked against the projection
    # formula on each side.
    common_id = comparison._common_source_identity(raw, enriched)
    assert comparison._common_source_identity(enriched, raw) == common_id
    assert comparison._common_source_identity(raw, raw) == common_id
    assert common_id == comparison._projection_id(comparison._original_projection(raw))
    assert common_id == comparison._projection_id(comparison._original_projection(enriched))
    # The exact original, scope, chunk and block correspondence.
    assert (raw.revisions, raw.dependencies, raw.blocks) == (
        enriched.revisions,
        enriched.dependencies,
        enriched.blocks,
    )
    assert len(raw.rows) == len(enriched.rows) == 2
    raw_evidence = {(r.chunk_bytes, r.source_bytes, r.scope_bytes) for r in raw.rows}
    enriched_evidence = {(r.chunk_bytes, r.source_bytes, r.scope_bytes) for r in enriched.rows}
    assert len(raw_evidence) == 2 and raw_evidence == enriched_evidence
    # The accepted representation and its indexed rendered text differ:
    # the genuine accepted annotation changed the rendered evidence.
    for key, raw_row, enriched_row in real_pair["matched"]:
        raw_decl = json.loads(raw_row.declaration_bytes)
        enriched_decl = json.loads(enriched_row.declaration_bytes)
        assert (raw_decl["revision_id"], raw_decl["extraction_id"], raw_decl["chunk_id"]) == key
        assert raw_decl["representation_id"] != enriched_decl["representation_id"]
        assert raw_decl["rendered_sha256"] != enriched_decl["rendered_sha256"]
        assert raw_row.rendered_bytes != enriched_row.rendered_bytes
        for side, decl, row in ((raw, raw_decl, raw_row), (enriched, enriched_decl, enriched_row)):
            assert hashlib.sha256(row.rendered_bytes).hexdigest() == decl["rendered_sha256"]
            if side is enriched:
                wire = next(
                    w
                    for w in d["wire_rows"]
                    if (w.revision_id, w.chunk_id) == (decl["revision_id"], decl["chunk_id"])
                )
                assert decl["rendered_sha256"] == wire.rendered_sha256
    # The matching query space, model definition, execution and
    # query-policy declaration on both cores, the shared chunk policy
    # and the shared membership.
    left, right = (json.loads(side.core_bytes) for side in (raw, enriched))
    assert left["embedding"]["space_id"] == SPACE_ID
    assert left["embedding"]["definition_fingerprint"] == DEFINITION_FINGERPRINT
    for key in (
        "query_execution_fingerprint",
        "query_policy_fingerprint",
        "normalization_policy_id",
    ):
        assert left["embedding"][key] == right["embedding"][key]
    assert left["chunk_policy_fingerprint"] == right["chunk_policy_fingerprint"]
    assert left["sources"] == right["sources"]
    # The distinct raw representation-policy fingerprint from the
    # selection lane setup is preserved on the raw core.
    raw_policy = schema.fingerprint(
        dict(
            kind="embedding-representation-policy-v1",
            policy=asdict(rr.Policy()),
            batch_policy=asdict(rr.BatchPolicy()),
        )
    )[7:]
    assert left["representation_policy_fingerprint"] == raw_policy
    assert left["representation_policy_fingerprint"] != right["representation_policy_fingerprint"]
    # The actual final validation fingerprint is bound on the enriched
    # side; the raw side keeps its exact raw build path validation
    # (the composition's passed state under its own validator).
    assert right["validation"] == dict(
        state="passed", validator_fingerprint=publication.ENRICHED_VERIFICATION_FINGERPRINT
    )
    assert left["validation"] == dict(state="passed", validator_fingerprint=h(3))
    assert (
        left["validation"]["validator_fingerprint"] != right["validation"]["validator_fingerprint"]
    )
    # The witness independently derives the matching revisions,
    # extraction, source and chunk bytes from the actual original
    # store, and each declaration is the admitted wire row itself.
    raw_map_rows = rrs.parse(raw.row_map_bytes).rows
    for side, admitted in ((raw, raw_map_rows), (enriched, d["wire_rows"])):
        for row in side.rows:
            decl = json.loads(row.declaration_bytes)
            bundle = ingestion_store.load(d["store"], d["derived"], decl["bundle_container_id"])
            assert bundle.revision.revision_id == decl["revision_id"]
            assert bundle.dependency.extraction_id == decl["extraction_id"]
            chunk = next(c for c in bundle.chunks if c.chunk_id == decl["chunk_id"])
            assert row.source_bytes == _json(bundle.revision.source.model_dump(mode="json"))
            assert row.chunk_bytes == _json(chunk.model_dump(mode="json"))
            assert row.scope_bytes == _json(bundle.scope.model_dump(mode="json"))
            admitted_row = next(r for r in admitted if r.ordinal == decl["ordinal"])
            assert decl == asdict(admitted_row)
    # The matched eligible cohort is recorded 1:1 over the admitted
    # population; no result generalizes from an unmatched candidate.
    keys = [key for key, _, _ in real_pair["matched"]]
    assert len(keys) == len(set(keys)) == len(raw.rows) == len(enriched.rows) == 2
    # A caller-supplied label, catalog object or digest alone supplies
    # no comparative authority: the declared identifiers are never
    # compared.
    relabeled = catalog.Catalog(
        "sha256:" + "f" * 64,
        raw.core_bytes,
        raw.row_map_bytes,
        raw.revisions,
        raw.dependencies,
        raw.blocks,
        raw.rows,
        "sha256:" + "e" * 64,
    )
    assert comparison._common_source_identity(relabeled, enriched) == common_id
    print("actual matched original pair", raw.snapshot_id, enriched.snapshot_id, flush=True)
    print("phases=real_pair:1,common_id:1,independent_derivation:1,cohort:1")


def test_changed_source_and_chunk_policy_refuse_content_free(real_pair):
    d = real_pair["d"]
    raw, enriched = real_pair["raw"], real_pair["enriched"]
    # Actual changed source: one admitted row re-bound to the genuine
    # source of the other admitted original in the same store.
    first = raw.rows[0]
    first_decl = json.loads(first.declaration_bytes)
    bundle_ids = {json.loads(r.declaration_bytes)["bundle_container_id"] for r in raw.rows}
    other_id = next(i for i in bundle_ids if i != first_decl["bundle_container_id"])
    other = ingestion_store.load(d["store"], d["derived"], other_id)
    changed = dataclasses.replace(
        first, source_bytes=_json(other.revision.source.model_dump(mode="json"))
    )
    nominal = catalog.Catalog(
        raw.snapshot_id,
        raw.core_bytes,
        raw.row_map_bytes,
        raw.revisions,
        raw.dependencies,
        raw.blocks,
        (changed, *raw.rows[1:]),
        raw.catalog_id,
    )
    with pytest.raises(comparison.ComparisonError) as caught:
        comparison._common_source_identity(raw, nominal)
    assert caught.value.args == _REFUSAL
    with pytest.raises(comparison.ComparisonError) as caught:
        comparison._common_source_identity(nominal, enriched)
    assert caught.value.args == _REFUSAL
    # Actual changed chunk policy: one real native chunking run under a
    # different admitted policy definition.
    journey = d["journeys"]["a"]
    alt_policy = chunking.Policy(pair_max=640)
    nc.build(journey["registry"], journey["blocks"], *d["defs"], d["runtime"], "hello", alt_policy)
    alt_definition = nc._json(
        dict(
            version=1,
            kind="observed-local-native",
            policy=asdict(alt_policy),
            definitions=[nc._identity(value) for value in d["defs"]],
            query_input_sha256=nc._input_digest("hello", None),
            serialization=nc._SERIALIZATION,
        )
    ).decode()
    alt_policy_id = p.policy_id(alt_definition)[7:]
    row_map = json.loads(raw.row_map_bytes)
    assert row_map["chunk_policy_fingerprint"] != alt_policy_id
    row_map["chunk_policy_fingerprint"] = alt_policy_id
    changed_map = json.dumps(
        row_map, sort_keys=True, ensure_ascii=True, separators=(",", ":")
    ).encode("ascii")
    nominal = catalog.Catalog(
        raw.snapshot_id,
        raw.core_bytes,
        changed_map,
        raw.revisions,
        raw.dependencies,
        raw.blocks,
        raw.rows,
        raw.catalog_id,
    )
    with pytest.raises(comparison.ComparisonError) as caught:
        comparison._common_source_identity(raw, nominal)
    assert caught.value.args == _REFUSAL
    print("phases=changed_source:1,changed_chunk_policy:1,fixed_refusals:3")


def test_zero_row_original_catalog_closure_witness(real_pair, closure):
    d = closure["d"]
    cat = closure["loaded"]
    rev_e = closure["rev_e"]
    # A separate finished variant on a separate directory: the two
    # eligible rows stay intact and the rowless original is genuine.
    assert type(cat) is catalog.EnrichedCatalog
    assert cat.snapshot_id != real_pair["enriched"].snapshot_id
    assert cat.catalog_id != real_pair["enriched"].catalog_id
    assert len(cat.rows) == len(real_pair["enriched"].rows) == 2
    assert {_row_key(r) for r in cat.rows} == {key for key, _, _ in real_pair["matched"]}
    # The genuine original without an enriched row is retained in the
    # catalog closure: its revision and extraction dependency enter the
    # verified closure, its block bytes are retained, and its
    # membership entry carries no ordinal.
    bundle_e = ingestion_store.load(d["store"], d["derived"], closure["bundle_e_id"])
    assert bundle_e.revision.revision_id == rev_e.revision_id
    assert rev_e.revision_id in {json.loads(r)["revision_id"] for r in cat.revisions}
    assert len(cat.revisions) == 3 and len(cat.dependencies) == 3
    assert _json(bundle_e.blocks[0].model_dump(mode="json")) in cat.blocks
    core = json.loads(cat.core_bytes)
    assert core["sources"]["active_revisions"] == sorted(
        {
            d["journeys"]["a"]["rev_a"].revision_id,
            d["journeys"]["c"]["rev_a"].revision_id,
            rev_e.revision_id,
        }
    )
    assert core["sources"]["withdrawn_revisions"] == []
    assert core["row_count"] == 2
    assert core["validation"] == dict(
        state="passed", validator_fingerprint=publication.ENRICHED_VERIFICATION_FINGERPRINT
    )
    members = json.loads(cat.membership_bytes)
    entry_e = next(e for e in members["entries"] if e["revision_id"] == rev_e.revision_id)
    assert entry_e["ordinals"] == []
    assert {e["bundle_container_id"] for e in members["entries"]} == {
        r.bundle_container_id for r in d["wire_rows"]
    } | {closure["bundle_e_id"]}
    # The closure divergence from the two-original pair is reported
    # through the existing content-free boundary.
    with pytest.raises(comparison.ComparisonError) as caught:
        comparison._common_source_identity(real_pair["raw"], cat)
    assert caught.value.args == _REFUSAL
    print("phases=closure_witness:1,rowless_retained:1,fixed_refusal:1")
