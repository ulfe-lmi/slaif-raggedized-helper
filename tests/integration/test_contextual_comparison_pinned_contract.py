"""Normal private fixed comparison entry over the qualified pinned-query
fixture (OAP PAR-011-MATCHED-EVALUATION-ENTRY-A).

The fixed module-private entry
(``contextual_comparison._pinned_pair_comparison``) composes the
already qualified actual evidence: the independently held
expected-generation raw and enriched owners over the exact stores and
configured roots, the exact opened resident CPU encoder, and the
admitted held-out case sequence with its fixed gold.  It verifies both
family catalog identities and the common closed original evidence
before comparing (the existing checked source identity plus the
explicit row-by-row binding of the current authorized original row
scope, which the legacy projection does not cover), runs the fixed
normal raw and retained enriched query paths per case, and binds the
result deterministically to the common source and admitted experiment
inputs:

- one actual matched two-case witness (the qualified pinned-query
  fixture, the paired held-out cases with different question text):
  both family catalogs load through the fixed family loaders with
  distinct snapshot, catalog and query identities over the common
  checked source identity and agreeing row scopes; per case the
  fixed current provider supplies the full current authority, the
  existing case-scope helper admits the effective case scope from the
  genuine declared case scope under a broader outer grant, and both
  real query paths observe fresh current authority at every real
  boundary (the raw path three times; the retained enriched path four
  times, its second before_encode after the full held-catalog
  revalidation) while serving under the fresh bounded intersection
  with the admitted case scope, so the outer grant cannot broaden the
  case's declared retrieval scope; the per-case paired payload,
  question and ranking identities match only the corresponding
  evidence of that case, the common encoder declaration and policy
  epoch are declared across the cohort, the final reported result
  revalidates the original provider, the judged and ranked original
  chunk IDs ground in both actual catalog projections, and each side
  scores its own fixed ranking with the existing bounded rank
  metrics (undefined values and ties preserved);
- a bounded top-k witness: the same two cases under k=1 admit
  different per-case recall outcomes from the one bounded top-1
  candidate while the per-case payloads and admitted scopes stay
  bound;
- bounded refusals with the fixed content-free boundary and the
  durable evidence unchanged: a stale fresh observation at the
  retained enriched path's second real before_encode boundary
  (after the genuine held-catalog revalidation) withholds the report,
  and a crossed family owner refuses before any policy call, encoder
  start or revalidation.

All synthetic and offline: the owned 127.0.0.1 loopback, the cached
synthetic native fixture and the approved pinned synthetic CPU setup
are the only execution; the resident session runs the controlled
synthetic worker and loads no model package or weights, and no
representative measurement, deployed service, GPU, precision or
installed-service qualification is established.  Baseline NOT_RUN.
DHA NONE.
"""

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: F401
from test_parent_request_seam_composition import (  # noqa: F401
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_catalog_composition import call  # noqa: F401
from test_enriched_snapshot_query_composition import (  # noqa: F401
    EPOCH,
    EPOCH_OTHER,
    TEXT,
    _acquire,
    _authority,
    _bound_builder,
    _provider,
    _rows_ids,
    _session,
)
from test_enriched_snapshot_selection_composition import (  # noqa: F401, E402
    enc,
    final_id_of,
    publish,
    raw_snapshot,
    select,
)
from test_enriched_snapshot_source_rows_composition import (  # noqa: F401
    _durable_evidence,
    _forbidden_session,
)
from test_enriched_verified_partition_composition import (  # noqa: F401
    _durable,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: F401
    _counts,
    dual,
    wire,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401
    restore_owned_directories,
)
from test_raw_snapshot_files_composition import complete  # noqa: F402

from slaif_raggedized_helper import (  # noqa: E402
    contextual_comparison as comparison,
)
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as records,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_lexical_search as lexical,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_publication as publication,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)
from slaif_raggedized_helper import (  # noqa: E402
    text_evaluation_dataset as dataset_module,
)
from slaif_raggedized_helper import (  # noqa: E402
    text_evaluation_gold_binding as gold_module,
)
from slaif_raggedized_helper import (  # noqa: E402
    vector_codec,
)

_PAIR_REFUSAL = ("comparison paired result refused",)
QUESTION_M2 = "second document."
CUTOFFS = (20, 60)

CASE_BOUNDARIES = (
    "before_case",
    "before_encode",
    "before_retrieval",
    "before_return",
    "before_encode",
    "before_encode",
    "before_retrieval",
    "before_return",
)


def _gold_span(d, name):
    """The genuine gold span of one document: its first source
    fragment of the owned target chunk, against the actual block."""
    target = d["targets"][name]
    fragment = next(f for f in target.fragments if f.kind == "source")
    bundle = d["bundles"][name]
    block = next(b for b in bundle.blocks if b.block_id == fragment.block_id)
    text = block.text[fragment.start:fragment.end]
    return dict(
        revision_id=d["journeys"][name]["rev_a"].revision_id,
        extraction_id=d["journeys"][name]["extraction_id"],
        block_id=fragment.block_id,
        start=fragment.start,
        end=fragment.end,
        text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
    )


def _dataset_bytes(d):
    """The fixed two-case held-out dataset with different question
    text per case and the genuine declared source scope of the owned
    bundles (narrower than the broader outer grant)."""
    scope = d["bundles"]["a"].scope
    scope_decl = dict(
        corpora=[scope.corpus],
        versions=([scope.version] if scope.version is not None else []),
        labels=list(scope.labels),
    )

    def case(cid, question, name):
        return dict(
            case_id=cid,
            family_id="family-1",
            split="held_out",
            origin="synthetic",
            authorship_ref="oap/synthetic-authorship-v1",
            rights_ref="oap/synthetic-rights-v1",
            split_review_ref="oap/synthetic-split-review-v1",
            question=question,
            language="en",
            product=None,
            version=None,
            scope=scope_decl,
            answerability="answerable",
            modality="text",
            acceptable_facts=[f"the original cited span grounds {cid}"],
            disallowed_claims=[],
            requirements=[
                dict(requirement_id=f"req-{cid}", grade=2, alternatives=[[_gold_span(d, name)]])
            ],
        )

    root = dict(
        schema=1,
        kind="slaif-text-evaluation-dataset-v1",
        namespace="oap-011",
        split_policy_ref="oap/synthetic-split-policy-v1",
        cases=[case("m1", TEXT, "a"), case("m2", QUESTION_M2, "c")],
    )
    return json.dumps(
        root, sort_keys=True, ensure_ascii=True, separators=(",", ":")
    ).encode("ascii")


def _bundle_ids(d):
    return tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}))


def _world(d, tmp_path, monkeypatch):
    """The qualified pinned-query world: both actual families held on
    their exact roots and one separately controlled resident CPU
    session, exactly as the pinned fixture materializes them."""
    _, raw_files = raw_snapshot(d)
    _ = _forbidden_session(monkeypatch)
    enriched_root = tmp_path / "enriched-data"
    enriched_root.mkdir(mode=0o700)
    raw_root = tmp_path / "raw-data"
    raw_root.mkdir(mode=0o700)
    encoder, identity = _session(d, tmp_path, monkeypatch)
    staged = _bound_builder(d, _rows_ids(d), identity)
    final = final_id_of(staged.core_bytes)
    published = publish(d, enriched_root, staged.core_bytes, staged.files)
    assert published.created and published.snapshot_id == final
    select(d, enriched_root, final)
    observation = [v2.POLICY]
    enriched_owner = pin.PinOwner()
    _acquire(d, enriched_root, enriched_owner, final, 1, observation)
    raw_mapping = json.loads(dict(raw_files)["map"])
    raw_mapping.update(
        space_id=identity["space"], definition_fingerprint=identity["definition"]
    )
    for raw_row in raw_mapping["rows"]:
        batch_id = raw_row["batch_container_id"]
        stored = d["derived"].load(batch_id)
        before = derived_store._encode(derived_store._parse(stored.manifest)["metadata"])
        matrix = bs.load(d["derived"], batch_id, before).matrix
        payload = vector_codec.encode(matrix, bs.POLICY).container
        metadata = json.loads(before)
        metadata["dependencies"].update(
            space_id=identity["space"],
            definition_fingerprint=identity["definition"][7:],
            inventory_id=identity["inv"].inventory_id,
        )
        blob = wire(metadata)
        raw_row["batch_container_id"] = bs.publish(d["derived"], blob, payload)
        raw_row["batch_metadata_sha256"] = hashlib.sha256(blob).hexdigest()
    ids = tuple(sorted({r["bundle_container_id"] for r in raw_mapping["rows"]}))
    raw_core, payloads = complete(d["store"], d["derived"], raw_mapping, ids)
    raw_core["embedding"].update(
        query_policy_fingerprint=identity["policy"],
        query_execution_fingerprint=identity["execution"],
    )
    raw_pub = publication.publish_directory(
        d["store"], d["derived"], str(raw_root), enc(raw_core), payloads
    )
    selection.compare_and_select_data(
        d["store"], d["derived"], str(raw_root), raw_pub.snapshot_id, None
    )
    raw_owner = pin.PinOwner()
    raw_owner.acquire_selected_data(d["store"], d["derived"], str(raw_root))
    return dict(
        encoder=encoder,
        identity=identity,
        raw_root=raw_root,
        enriched_root=enriched_root,
        raw_owner=raw_owner,
        enriched_owner=enriched_owner,
        final=final,
        raw_snapshot_id=raw_pub.snapshot_id,
    )


def _durable_pre(d):
    counts = _counts(d)
    trees, evidence = _durable(d)
    return counts, trees, evidence


def _durable_post(d, pre):
    counts, trees, evidence = _durable_pre(d)
    assert counts == pre[0]
    for root in (d["store_root"], d["handles"]["a"][2], d["handles"]["c"][2]):
        assert trees[str(root)] == pre[1][str(root)]
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre[2][h[2]]


def test_matched_pinned_pair_reports_per_case_evidence(
    dual, tmp_path, monkeypatch, restore_owned_directories  # noqa: F811
):
    d = dual
    w = _world(d, tmp_path, monkeypatch)
    dataset_bytes = _dataset_bytes(d)
    bundle_ids = _bundle_ids(d)
    provider = _provider([_authority()])
    try:
        result = comparison._pinned_pair_comparison(
            d["store"],
            d["derived"],
            str(w["raw_root"]),
            w["raw_owner"],
            str(w["enriched_root"]),
            w["enriched_owner"],
            w["encoder"],
            dataset_bytes,
            bundle_ids,
            provider,
            dense_k=60,
            lexical_k=60,
            partition_cap=60,
            k=60,
            cutoffs=CUTOFFS,
            deadline_ms=120000,
        )
        # Both family catalogs through the fixed family loaders: the
        # common checked source identity and the distinct family
        # identities.
        raw_catalog = catalog.load_catalog(
            d["store"], d["derived"], str(w["raw_root"]), w["raw_snapshot_id"]
        )
        enriched_catalog = call(d, w["enriched_root"], w["final"])
        common_id = comparison._common_source_identity(raw_catalog, enriched_catalog)
        assert type(result) is comparison._PairedComparisonResult
        assert result.common_source_id == common_id
        assert result.raw_snapshot_id == w["raw_snapshot_id"]
        assert result.enriched_snapshot_id == w["final"]
        assert result.raw_snapshot_id != result.enriched_snapshot_id
        assert result.raw_catalog_id == raw_catalog.catalog_id
        assert result.enriched_catalog_id == enriched_catalog.catalog_id
        assert result.raw_catalog_id != result.enriched_catalog_id
        # The common encoder declaration and current policy epoch
        # declared across the cohort.
        assert result.query_execution_fingerprint == w["identity"]["execution"]
        assert result.policy_epoch == EPOCH
        # The actual outer-provider call graph: the case scope bound
        # before each case, the raw path three real boundaries, the
        # retained enriched path four (its second before_encode after
        # the full held-catalog revalidation), and the final reported
        # result.
        assert tuple(provider.boundaries) == CASE_BOUNDARIES * 2 + ("before_report",)
        # The broader outer grant and the exact narrower admitted case
        # scope.
        effective = records.Grants(
            schema_version=1, corpora=("ctx",), versions=("1",), labels=("internal",)
        )
        scope_grants, scope_restrictions = lexical._authority(effective, None)
        scope_sha = lexical._authority_hash(scope_grants, scope_restrictions)
        outer_grants, outer_restrictions = lexical._authority(GRANTS_OK, None)
        outer_sha = lexical._authority_hash(outer_grants, outer_restrictions)
        assert scope_sha != outer_sha
        # The per-case bound evidence over the admitted held-out
        # sequence: the genuine question texts differ per case, the
        # paired payload matches the actual session encoding, and the
        # admitted effective scope (not the broader outer grant) is the
        # authority both paths served under.
        chunk_a = d["targets"]["a"].chunk_id
        chunk_c = d["targets"]["c"].chunk_id
        (m1, m2) = result.cases
        assert (m1[0], m2[0]) == ("m1", "m2")
        session_payload = w["identity"]["query"].payload_sha256
        for entry in (m1, m2):
            assert entry[2] == session_payload
            assert entry[3] == scope_sha
        assert m1[1] == ((chunk_a, 2),)
        assert m2[1] == ((chunk_c, 2),)
        # The ranked original chunk IDs ground in both actual catalog
        # projections; the fused evidence of both families agrees on
        # this fixture case, with the gold chunk returned first.
        assert m1[4] == m1[5] == (chunk_a, chunk_c)
        assert m2[4] == m2[5] == (chunk_a, chunk_c)
        # Each side scores its own fixed ranking over the common case
        # gold with the existing bounded rank metrics.
        for aggregate in (result.raw_aggregate, result.enriched_aggregate):
            assert (
                aggregate.total_queries,
                aggregate.defined_queries,
                aggregate.undefined_empty_gold_queries,
            ) == (2, 2, 0)
            assert [k.mean_recall for k in aggregate.at_k] == [1.0, 1.0]
        # The deterministic paired result bound to the common source
        # and admitted experiment inputs recomputes from the reported
        # evidence.
        dataset = dataset_module.admit(dataset_bytes)
        gold = gold_module.bind(d["store"], d["derived"], dataset_bytes, bundle_ids)
        assert result.dataset_id == dataset.dataset_id
        assert result.split_id == dataset.split_id
        assert result.dataset_sha256 == hashlib.sha256(dataset_bytes).hexdigest()
        assert result.gold_binding_id == gold.binding_id
        assert result.paired_result_id == comparison._paired_result_identity(
            common_id,
            result.raw_snapshot_id,
            result.enriched_snapshot_id,
            result.raw_catalog_id,
            result.enriched_catalog_id,
            dataset,
            gold,
            list(result.cases),
            result.query_execution_fingerprint,
            result.policy_epoch,
            (60, 60, 60, 60),
            CUTOFFS,
            result.raw_aggregate,
            result.enriched_aggregate,
        )
        # The honest synthetic markers, with no precision or
        # installed-service claim.
        assert (
            result.execution_origin,
            result.authorization_status,
            result.qualification,
        ) == ("SUPPLIED_UNVERIFIED", "SUPPLIED_POLICY_PROVIDER_ONLY", "NOT_QUALIFIED")
        # The borrowed owners stay active for the caller's lifetime.
        assert w["raw_owner"].state == "ACTIVE"
        assert w["enriched_owner"].state == "ACTIVE"
        assert w["encoder"]._state == "open"
        print(
            "actual matched paired cohort",
            result.raw_snapshot_id,
            result.enriched_snapshot_id,
            result.paired_result_id,
            flush=True,
        )
        print(
            "phases=matched:1,per_case:2,admitted_scope:1,cohort_policy:1,metrics:2"
        )
    finally:
        w["raw_owner"].close()
        w["enriched_owner"].close()
        w["encoder"].close()


def test_bounded_top_k_keeps_per_case_evidence_bound(
    dual, tmp_path, monkeypatch, restore_owned_directories  # noqa: F811
):
    d = dual
    w = _world(d, tmp_path, monkeypatch)
    dataset_bytes = _dataset_bytes(d)
    provider = _provider([_authority()])
    try:
        result = comparison._pinned_pair_comparison(
            d["store"],
            d["derived"],
            str(w["raw_root"]),
            w["raw_owner"],
            str(w["enriched_root"]),
            w["enriched_owner"],
            w["encoder"],
            dataset_bytes,
            _bundle_ids(d),
            provider,
            dense_k=1,
            lexical_k=1,
            partition_cap=1,
            k=1,
            cutoffs=(1,),
            deadline_ms=120000,
        )
        chunk_a = d["targets"]["a"].chunk_id
        chunk_c = d["targets"]["c"].chunk_id
        (m1, m2) = result.cases
        # One bounded top-1 candidate set per family; the per-case
        # payload, question and admitted scope stay bound while the
        # per-case recall outcomes differ on the same gold.
        assert m1[4] == m1[5] == (chunk_a,)
        assert m2[4] == m2[5] == (chunk_a,)
        assert m1[1] == ((chunk_a, 2),) and m2[1] == ((chunk_c, 2),)
        session_payload = w["identity"]["query"].payload_sha256
        assert m1[2] == m2[2] == session_payload
        for aggregate in (result.raw_aggregate, result.enriched_aggregate):
            assert (
                aggregate.total_queries,
                aggregate.defined_queries,
                aggregate.undefined_empty_gold_queries,
            ) == (2, 2, 0)
            (first, second) = aggregate.query_results
            assert first.at_k[0].recall == 1.0
            assert second.at_k[0].recall == 0.0
            assert aggregate.at_k[0].mean_recall == 0.5
        assert result.query_execution_fingerprint == w["identity"]["execution"]
        assert result.policy_epoch == EPOCH
        assert w["raw_owner"].state == "ACTIVE"
        print(
            "phases=top_k:1,per_case_bound:2,distinct_recall:2"
        )
    finally:
        w["raw_owner"].close()
        w["enriched_owner"].close()
        w["encoder"].close()


def test_stale_observation_at_real_query_boundary_refuses_content_free(
    dual, tmp_path, monkeypatch, restore_owned_directories  # noqa: F811
):
    d = dual
    w = _world(d, tmp_path, monkeypatch)
    dataset_bytes = _dataset_bytes(d)
    pre = _durable_pre(d)
    # The fresh current authority changes at the retained enriched
    # path's second real before_encode boundary, after its genuine
    # full held-catalog revalidation.
    state = [_authority(EPOCH)] * 5 + [_authority(EPOCH_OTHER)] * 3
    provider = _provider(state)
    try:
        with pytest.raises(comparison.ComparisonError) as caught:
            comparison._pinned_pair_comparison(
                d["store"],
                d["derived"],
                str(w["raw_root"]),
                w["raw_owner"],
                str(w["enriched_root"]),
                w["enriched_owner"],
                w["encoder"],
                dataset_bytes,
                _bundle_ids(d),
                provider,
                dense_k=60,
                lexical_k=60,
                partition_cap=60,
                k=60,
                cutoffs=CUTOFFS,
                deadline_ms=120000,
            )
        assert caught.value.args == _PAIR_REFUSAL
        assert tuple(provider.boundaries) == (
            "before_case",
            "before_encode",
            "before_retrieval",
            "before_return",
            "before_encode",
            "before_encode",
        )
        # The held pin and the durable evidence stay unchanged, with
        # no report object released.
        _durable_post(d, pre)
        assert w["raw_owner"].state == "ACTIVE"
        assert w["enriched_owner"].state == "ACTIVE"
        assert w["encoder"]._state == "open"
        print("phases=stale_boundary:1,refusals:1,evidence_unchanged:1")
    finally:
        w["raw_owner"].close()
        w["enriched_owner"].close()
        w["encoder"].close()


def test_crossed_family_boundary_refuses_before_any_policy_call(
    dual, tmp_path, restore_owned_directories  # noqa: F811
):
    d = dual
    raw_root = tmp_path / "raw-data"
    raw_root.mkdir(mode=0o700)
    raw_core, raw_files = raw_snapshot(d)
    raw_pub = publication.publish_directory(
        d["store"], d["derived"], str(raw_root), raw_core, raw_files
    )
    selection.compare_and_select_data(
        d["store"], d["derived"], str(raw_root), raw_pub.snapshot_id, None
    )
    raw_owner = pin.PinOwner()
    raw_owner.acquire_selected_data(d["store"], d["derived"], str(raw_root))
    dataset_bytes = _dataset_bytes(d)
    provider = _provider([_authority()])
    try:
        # The raw family owner on the enriched slot: the fixed
        # boundary refuses content-free before any policy call,
        # encoder start or revalidation.
        with pytest.raises(comparison.ComparisonError) as caught:
            comparison._pinned_pair_comparison(
                d["store"],
                d["derived"],
                str(raw_root),
                raw_owner,
                str(tmp_path / "enriched-data"),
                raw_owner,
                None,
                dataset_bytes,
                _bundle_ids(d),
                provider,
            )
        assert caught.value.args == _PAIR_REFUSAL
        assert provider.boundaries == []
        assert raw_owner.state == "ACTIVE"
        print("phases=crossed_family:1,refusal_before_policy:1")
    finally:
        raw_owner.close()


def test_unrepresented_gold_requirement_refuses_before_dispatch(
    dual, tmp_path, monkeypatch, restore_owned_directories  # noqa: F811
):
    d = dual
    # The original-backed two-requirement case: the first case keeps
    # its genuine grounded requirement and gains a second requirement
    # over the exact first source fragment of another actual original
    # chunk of bundle a, a chunk absent from both held ranking
    # catalogs.  The gold binding admits all three actual spans.
    case_document = json.loads(_dataset_bytes(d))
    bundle = d["bundles"]["a"]
    selected = d["targets"]["a"].chunk_id
    target = next(
        row
        for row in bundle.chunks
        if row.chunk_id != selected
        and any(fragment.kind == "source" for fragment in row.fragments)
    )
    fragment = next(f for f in target.fragments if f.kind == "source")
    block = next(b for b in bundle.blocks if b.block_id == fragment.block_id)
    span = dict(
        revision_id=target.revision_id,
        extraction_id=target.extraction_id,
        block_id=fragment.block_id,
        start=fragment.start,
        end=fragment.end,
        text_sha256=hashlib.sha256(
            block.text[fragment.start : fragment.end].encode("utf-8")
        ).hexdigest(),
    )
    case_document["cases"][0]["requirements"].append(
        dict(requirement_id="req-unrepresented", grade=3, alternatives=[[span]])
    )
    dataset_bytes = json.dumps(
        case_document, sort_keys=True, ensure_ascii=True, separators=(",", ":")
    ).encode("ascii")
    bundle_ids = _bundle_ids(d)
    binding = gold_module.bind(d["store"], d["derived"], dataset_bytes, bundle_ids)
    assert binding.distinct_atom_count == 3
    assert target.chunk_id not in {row.chunk_id for row in d["wire_rows"]}
    w = _world(d, tmp_path, monkeypatch)
    provider = _provider([_authority()])
    try:
        # The bounded refusal is the fixed content-free boundary, and
        # it lands before dispatch: after the one case scope
        # observation no query effect boundary is reached.
        with pytest.raises(comparison.ComparisonError) as caught:
            comparison._pinned_pair_comparison(
                d["store"],
                d["derived"],
                str(w["raw_root"]),
                w["raw_owner"],
                str(w["enriched_root"]),
                w["enriched_owner"],
                w["encoder"],
                dataset_bytes,
                bundle_ids,
                provider,
                dense_k=2,
                lexical_k=2,
                partition_cap=2,
                k=2,
                cutoffs=(1, 2),
            )
        assert caught.value.args == _PAIR_REFUSAL
        assert tuple(provider.boundaries) == ("before_case",)
        assert w["raw_owner"].state == "ACTIVE"
        assert w["enriched_owner"].state == "ACTIVE"
        print("phases=unrepresented_requirement:1,refusal_before_dispatch:1")
    finally:
        w["raw_owner"].close()
        w["enriched_owner"].close()
        w["encoder"].close()
