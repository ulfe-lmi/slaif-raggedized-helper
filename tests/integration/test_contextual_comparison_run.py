"""Paired held-out matched-evaluation fixture
(OAP PAR-011-MATCHED-EVALUATION-FIXTURE-A).

The reusable paired input and scoring witness for the final matched
evaluation: one closed set of synthetic originals (the owned dual
fixture) is physically finalized on separate immutable directories
through the qualified actual raw and enriched build paths, with the
actual tokenizer and resident query execution identities bound into
both physical manifests, while the distinct expected selections are
retained.  A small fixed held-out case sequence is declared before
ranking: one original-backed positive and one explicitly unanswerable
empty-gold case, admitted as canonical dataset bytes with the
approved gold spans bound through ``text_evaluation_gold_binding.bind``
on the exact shared originals.  The fixed genuine raw and enriched
rankers run with one admitted synthetic CPU query payload per case,
the ranked chunk IDs are scored via the existing supplied-rank metrics
functions, and the bounded independent oracle re-derives the hit
positions, per-case denominators and aggregate values.  The observed
paired values are preserved verbatim, including ties and regressions;
the raw and enriched results are never forced equal.

The module-level declarations (the cohort order, the fixed query
texts, the effective scope, the cutoffs and the budget) and the
helpers (the dataset builder, the gold derivation, the physical pair
setup and the oracle) stay importable for the final comparison over
the normal pinned query paths.  The reusable test-local held pair
view borrows the fixture's already-open stores and the two real
separate generation-one roots to return the two actual independently
owned expected ID-and-generation pin owner objects plus the same
fixed query authority provider for both, for the succeeding normal
comparison witness over the normal pinned query entry points.  This
lane exercises the direct ranker boundary, that held resource
adapter and the reproducible held-out comparison through the normal
private pinned paired entry: the fixed cohort runs once through the
entry on the same held resources, canonical dataset bytes, original
source-backed gold bundles and fixed current policy, the exact
crossed-family refusal witness runs at the entry boundary, and the
normal result rankings, gold, per-k metric values and paired result
identity are asserted against the independent fixture oracle and the
direct structural run, with the reproducible normal-run metric
receipt recorded for the benchmark note.  No product change is made
by this lane, and the synthetic measurement carries no
representative quality claim.  All synthetic and offline: the owned
127.0.0.1 loopback and the approved cached native plus synthetic
resident CPU fixtures are the only execution.  Baseline NOT_RUN,
DHA NONE.
"""

from contextlib import ExitStack, contextmanager
from dataclasses import asdict, replace
import hashlib
import json
import math
import pytest
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_contextualization_owned_reuse import POLICY  # noqa: E402
from test_cpu_embedding_backend import make_tree  # noqa: E402
from test_cpu_embedding_worker_composition import FAKE  # noqa: E402
from test_enriched_snapshot_catalog_composition import call  # noqa: E402
from test_enriched_snapshot_file_builder_composition import econtext  # noqa: E402
from test_enriched_snapshot_selection_composition import (  # noqa: E402, F401
    dual,
    enc,
    publish,
    raw_snapshot,
)
from test_enriched_verified_partition_composition import _owners  # noqa: E402
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    canonical_map,
    wire,
)
from test_parent_request_seam_composition import GRANTS_OK, TEMPLATE_ID  # noqa: E402
from test_raw_snapshot_files_composition import complete  # noqa: E402

from slaif_raggedized_helper import (  # noqa: E402
    cpu_embedding_worker,
    derived_store,
    embedding_artifacts,
    embedding_batch_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    contextual_comparison,
    native_tokenizers,
    provenance_records,
    query_embedding,
    raw_hybrid_search,
    raw_lexical_search,
    raw_snapshot_catalog,
    raw_snapshot_dense,
    raw_snapshot_pin,
    raw_snapshot_publication,
    raw_snapshot_query,
    raw_snapshot_selection,
)
from slaif_raggedized_helper import raw_snapshot_file_builder, vector_codec  # noqa: E402
from slaif_raggedized_helper import supplied_rank_metrics as metrics  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    text_evaluation_dataset,
    text_evaluation_gold_binding,
)

# The fixed held-out case sequence, declared before ranking: the cohort
# order, the shared fixed query texts, the exact grade, the effective
# scope, the cutoffs and the budget declarations.
LANE = "PAR-011-MATCHED-EVALUATION-FIXTURE-A"
COHORT = ("m1", "m2")
QUESTIONS = {
    "m1": "Which document repeatedly states the phrase hello world?",
    "m2": "What is the current weather forecast on the moon?",
}
GRADE = 3
EFFECTIVE_SCOPE = dict(corpora=["ctx"], versions=["1"], labels=["internal"])
CUTOFFS = (1, 2)
SEARCH_K = 2
# The normal paired entry cutoffs: the small structural fixture
# cutoffs plus the two larger reported cutoffs.
PAIRED_CUTOFFS = (1, 2, 20, 60)
# The bounded monotonic deadline of the normal paired entry over the
# fixed two-case sequence, in milliseconds.
PAIRED_ENTRY_DEADLINE_MS = 90000
BUDGET = dict(wall_seconds=120, cpu_seconds=60, address_bytes=1024 ** 3, threads=1)
DATASET_NAMESPACE = "slaif.matched-evaluation.fixture-a"
SPLIT_POLICY_REF = "oap-par-011-matched-evaluation-fixture-a:held-out:fixed-cohort"
# The one bounded monotonic deadline shared by both expected pin
# acquisitions of the reusable held pair view, within the existing
# 120-second acquisition ceiling.
HELD_ACQUIRE_DEADLINE_S = 30.0
# The fixed query authority epoch returned by the shared fixed
# provider at every boundary (supplied policy provider only).
AUTHORITY_EPOCH = "7" * 64
CPU_PYTHON_ROOT = Path(
    "/home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu"
)
CPU_PACKAGES_ROOT = Path("/tmp/slaif-root-011-synthetic-cpu-v2-654c6fa5/packages")


def _canonical(obj):
    return json.dumps(
        obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    ).encode("ascii")


def _original_json(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def _fingerprint(domain, obj):
    return "sha256:" + hashlib.sha256(domain + _canonical(obj)).hexdigest()


def _close(actual, expected):
    if expected is None:
        assert actual is None
        return
    assert actual is not None and math.isclose(
        actual, expected, rel_tol=1e-12, abs_tol=1e-15
    )


def derive_gold(d):
    """The approved gold of the positive case: the first source
    fragment of the actual original chunk indexed in both families, on
    the first synthetic document, with the one covering stored original
    chunk derived independently from the store."""
    bundle = d["bundles"]["a"]
    target = d["targets"]["a"]
    stored = next(chunk for chunk in bundle.chunks if chunk.chunk_id == target.chunk_id)
    fragment = stored.fragments[0]
    assert fragment.kind == "source"
    block = next(b for b in bundle.blocks if b.block_id == fragment.block_id)
    assert block.origin == "native" and block.kind != "visual"
    assert fragment.copied_text == block.text[fragment.start : fragment.end]
    span = (
        d["journeys"]["a"]["rev_a"].revision_id,
        d["journeys"]["a"]["extraction_id"],
        fragment.block_id,
        fragment.start,
        fragment.end,
        hashlib.sha256(fragment.copied_text.encode("utf-8")).hexdigest(),
    )
    covering = [
        chunk
        for chunk in bundle.chunks
        if any(
            f.kind == "source"
            and f.block_id == fragment.block_id
            and f.start <= fragment.start
            and fragment.end <= f.end
            for f in chunk.fragments
        )
    ]
    assert len(covering) == 1 and covering[0].chunk_id == target.chunk_id
    return span, stored.chunk_id


def dataset_bytes(span):
    """The canonical dataset bytes: the fixed held-out case sequence
    with the approved gold span on the positive case and the
    explicitly unanswerable empty-gold case."""

    def case(case_id, question, answerability, requirements, facts):
        return dict(
            case_id=case_id,
            family_id="matched",
            split="held_out",
            origin="synthetic",
            authorship_ref="oap-par-011-matched-evaluation-fixture-a:authorship:" + case_id,
            rights_ref="oap-par-011-matched-evaluation-fixture-a:rights:" + case_id,
            split_review_ref="oap-par-011-matched-evaluation-fixture-a:split:" + case_id,
            question=question,
            language="en",
            product=None,
            version=None,
            scope=dict(
                corpora=list(EFFECTIVE_SCOPE["corpora"]),
                versions=list(EFFECTIVE_SCOPE["versions"]),
                labels=list(EFFECTIVE_SCOPE["labels"]),
            ),
            answerability=answerability,
            modality="text",
            acceptable_facts=facts,
            disallowed_claims=[],
            requirements=requirements,
        )

    return _canonical(
        dict(
            schema=1,
            kind="slaif-text-evaluation-dataset-v1",
            namespace=DATASET_NAMESPACE,
            split_policy_ref=SPLIT_POLICY_REF,
            cases=[
                case(
                    "m1",
                    QUESTIONS["m1"],
                    "answerable",
                    [
                        dict(
                            requirement_id="r1",
                            grade=GRADE,
                            alternatives=[
                                [
                                    dict(
                                        revision_id=span[0],
                                        extraction_id=span[1],
                                        block_id=span[2],
                                        start=span[3],
                                        end=span[4],
                                        text_sha256=span[5],
                                    )
                                ]
                            ],
                        )
                    ],
                    ["the first document repeatedly states the phrase hello world"],
                ),
                case("m2", QUESTIONS["m2"], "unanswerable", [], []),
            ],
        )
    )


def oracle_query(gold, ranking, cutoffs):
    """Independent bounded re-derivation of the documented supplied-rank
    values from the observed inputs only: the first hit position, the
    per-case positive-gold denominator and the at-k values."""
    grades = dict(gold)
    positive = sorted((grade for _, grade in gold if grade > 0), reverse=True)
    denominator = len(positive)
    rows = []
    for k in cutoffs:
        window = ranking[:k]
        relevant = sum(1 for ident in window if grades.get(ident, 0) > 0)
        hit_position = next(
            (rank for rank, ident in enumerate(window, 1) if grades.get(ident, 0) > 0),
            None,
        )
        reciprocal_rank = 0.0 if hit_position is None else 1.0 / hit_position
        dcg = math.fsum(
            (2 ** grades.get(ident, 0) - 1) / math.log2(rank + 1)
            for rank, ident in enumerate(window, 1)
        )
        idcg = math.fsum(
            (2 ** grade - 1) / math.log2(rank + 1)
            for rank, grade in enumerate(positive[:k], 1)
        )
        rows.append(
            dict(
                k=k,
                relevant=relevant,
                hit_position=hit_position,
                reciprocal_rank=reciprocal_rank,
                dcg=dcg,
                idcg=idcg,
                recall=relevant / denominator if denominator else None,
                ndcg=(dcg / idcg) if denominator else None,
                denominator=denominator,
            )
        )
    return rows


def oracle_aggregate(cases, cutoffs):
    """The independent bounded aggregate: the mean over the defined
    queries and the defined/undefined counts, from the same documented
    formulas."""
    total = len(cases)
    defined = sum(1 for _, gold, _ in cases if any(grade > 0 for _, grade in gold))
    rows = []
    for k in cutoffs:
        values = [
            oracle_query(gold, ranking, (k,))[0]
            for _, gold, ranking in cases
            if any(grade > 0 for _, grade in gold)
        ]
        rows.append(
            dict(
                k=k,
                total=total,
                defined=defined,
                undefined=total - defined,
                mean_recall=math.fsum(v["recall"] for v in values) / defined
                if defined
                else None,
                mrr=math.fsum(v["reciprocal_rank"] for v in values) / defined
                if defined
                else None,
                mean_ndcg=math.fsum(v["ndcg"] for v in values) / defined
                if defined
                else None,
            )
        )
    return rows


def resident_encoder(d, tmp_path, monkeypatch):
    """The common resident identity setup: the approved cached native
    artifact tree with the actual tokenizer bytes, the synthetic
    framework worker and the isolated CPU runtime."""
    cpu_root = tmp_path / "matched-cpu-artifacts"
    manifest, _, _, definition, token = make_tree(cpu_root)
    data = d["defs"][1].artifact.read_bytes()
    (cpu_root / "tokenizer.json").write_bytes(data)
    entry = next(item for item in manifest["files"] if item["role"] == "tokenizer")
    entry.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
    encoded_manifest = json.dumps(manifest).encode()
    inv = embedding_artifacts.verify_artifacts(encoded_manifest, cpu_root)
    token = replace(token, sha256=entry["sha256"])
    fake = tmp_path / "matched-synthetic-framework.py"
    fake.write_text(FAKE)
    worker_argv = cpu_embedding_worker._argv

    def isolated_fixture(*args):
        argv = worker_argv(*args)
        argv[argv.index("/worker.py") - 1] = str(fake)
        return argv

    monkeypatch.setattr(cpu_embedding_worker, "_argv", isolated_fixture)
    cpu_runtime = native_tokenizers.Runtime(
        CPU_PYTHON_ROOT, CPU_PACKAGES_ROOT, "python3.12"
    )
    worker_policy = cpu_embedding_worker.Policy(
        address_bytes=1024 ** 3, cpu_seconds=30, lifetime_seconds=120
    )
    encoder = query_embedding.ResidentQueryEncoder(
        encoded_manifest,
        cpu_root,
        definition,
        token,
        inv.inventory_id,
        d["runtime"],
        cpu_runtime,
        worker_policy=worker_policy,
    )
    return encoder, token, inv


def build_pair(d, tmp_path, space, model, execution, query_policy_id, inv):
    """Both physical representations from one closed set of synthetic
    originals with the common original projection: the actual staged
    builder output over the final enriched publication, and the exact
    existing raw build path, with the actual tokenizer and resident
    query execution identities bound into both physical manifests."""
    actual = vector_codec.encode(d["matrix"], embedding_batch_store.POLICY)
    batch = json.loads(d["batch_metadata"])
    assert batch["vector_container_sha256"] == actual.container_sha256
    batch["dependencies"].update(
        space_id=space, definition_fingerprint=model[7:], inventory_id=inv.inventory_id
    )
    metadata = wire(batch)
    identifier = embedding_batch_store.publish(d["derived"], metadata, actual.container)
    mapped = [
        replace(
            row,
            batch_container_id=identifier,
            batch_metadata_sha256=hashlib.sha256(metadata).hexdigest(),
        )
        for row in d["wire_rows"]
    ]
    header = dict(d["header"], space_id=space, definition_fingerprint=model)
    map_bytes = canonical_map(header, mapped)
    ids = tuple(sorted({row.bundle_container_id for row in mapped}))
    context = econtext(
        space_id=space,
        definition_fingerprint=model,
        query_policy_fingerprint=query_policy_id,
        query_execution_fingerprint=execution,
    )
    staged = raw_snapshot_file_builder.build_enriched(
        d["store"],
        d["derived"],
        map_bytes,
        ids,
        (),
        context,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=POLICY,
        policy_observation=lambda: POLICY,
    )
    snapshot_root = tmp_path / "matched-enriched"
    snapshot_root.mkdir(mode=0o700)
    final = publish(d, snapshot_root, staged.core_bytes, staged.files)
    verified = call(d, snapshot_root, final.snapshot_id)
    raw_core_bytes, raw_files = raw_snapshot(d)
    raw_mapping = json.loads(dict(raw_files)["map"])
    raw_mapping.update(space_id=space, definition_fingerprint=model)
    for raw_row in raw_mapping["rows"]:
        batch_id = raw_row["batch_container_id"]
        stored = d["derived"].load(batch_id)
        before = derived_store._encode(derived_store._parse(stored.manifest)["metadata"])
        stored_matrix = embedding_batch_store.load(d["derived"], batch_id, before).matrix
        container = vector_codec.encode(stored_matrix, embedding_batch_store.POLICY).container
        row_metadata = json.loads(before)
        row_metadata["dependencies"].update(
            space_id=space, definition_fingerprint=model[7:], inventory_id=inv.inventory_id
        )
        blob = wire(row_metadata)
        raw_row["batch_container_id"] = embedding_batch_store.publish(
            d["derived"], blob, container
        )
        raw_row["batch_metadata_sha256"] = hashlib.sha256(blob).hexdigest()
    raw_core, payloads = complete(d["store"], d["derived"], raw_mapping, ids)
    raw_core["embedding"].update(
        query_policy_fingerprint=query_policy_id,
        query_execution_fingerprint=execution,
    )
    raw_root = tmp_path / "matched-raw"
    raw_root.mkdir(mode=0o700)
    raw_pub = raw_snapshot_publication.publish_directory(
        d["store"], d["derived"], str(raw_root), enc(raw_core), payloads
    )
    raw_catalog = raw_snapshot_catalog.load_catalog(
        d["store"], d["derived"], str(raw_root), raw_pub.snapshot_id
    )
    # The actual expected-generation selections over the two genuine
    # roots: each exact first generation with its distinct family
    # pointer, retained for the later normal pinned witness.
    raw_selection = raw_snapshot_selection.compare_and_select_data(
        d["store"], d["derived"], str(raw_root), raw_pub.snapshot_id, None
    )
    assert (
        raw_selection.pointer.generation,
        raw_selection.pointer.snapshot_id,
        raw_selection.pointer.core_sha256,
    ) == (1, raw_pub.snapshot_id, raw_pub.snapshot_id[7:])
    assert raw_selection.data.snapshot_id == raw_pub.snapshot_id
    assert (raw_root / "current.json").read_bytes() == raw_selection.pointer.pointer_bytes
    assert raw_snapshot_selection.parse_pointer(
        raw_selection.pointer.pointer_bytes
    ) is not None
    assert json.loads(raw_selection.pointer.pointer_bytes)["kind"] == (
        "raw-snapshot-selection-data-v1"
    )
    enriched_selection = raw_snapshot_selection.compare_and_select_enriched_data(
        d["store"],
        d["derived"],
        str(snapshot_root),
        final.snapshot_id,
        None,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=POLICY,
        policy_observation=lambda: POLICY,
    )
    assert (
        enriched_selection.pointer.generation,
        enriched_selection.pointer.snapshot_id,
        enriched_selection.pointer.core_sha256,
    ) == (1, final.snapshot_id, final.snapshot_id[7:])
    assert enriched_selection.data.snapshot_id == final.snapshot_id
    assert (snapshot_root / "current.json").read_bytes() == (
        enriched_selection.pointer.pointer_bytes
    )
    assert raw_snapshot_selection.parse_enriched_pointer(
        enriched_selection.pointer.pointer_bytes
    ) is not None
    assert json.loads(enriched_selection.pointer.pointer_bytes)["kind"] == (
        "enriched-snapshot-selection-data-v1"
    )
    assert enriched_selection.pointer.pointer_bytes != raw_selection.pointer.pointer_bytes
    return dict(
        verified=verified,
        final=final,
        raw_catalog=raw_catalog,
        raw_pub=raw_pub,
        raw_root=raw_root,
        snapshot_root=snapshot_root,
        raw_selection=raw_selection,
        enriched_selection=enriched_selection,
        staged=staged,
        map_bytes=map_bytes,
        enriched_metadata=metadata,
        raw_core=raw_core,
    )


def _source_projection(data):
    """The common original projection of one held view's row map:
    the original chunk, revision, extraction, original scope and
    bundle declaration that both physical families must agree on.
    The stored embedding batch differs per physical representation
    and is resolved per family instead (see _resolve_family_batches).
    """
    return {
        (
            row.chunk_id,
            row.revision_id,
            row.extraction_id,
            row.source_scope_sha256,
            row.bundle_container_id,
            row.bundle_metadata_sha256,
        )
        for row in data.row_map.rows
    }


def _resolve_family_batches(d, data):
    """Resolve the distinct stored embedding batch declarations of
    one family's held row map, each exactly once, against that
    family's own held evidence.  Each physical representation stores
    its own embedding batches, so the batch identities are never
    compared across the two families: every distinct stored batch is
    loaded from the borrowed derived store and re-encoded, its
    metadata digest must equal the held rows' declared batch metadata
    digest, and every held partition row vector must equal the exact
    vector bytes of its declared batch at its declared batch ordinal,
    taken from the family's held dense partition."""
    batches = {}
    for row in data.row_map.rows:
        batches.setdefault(row.batch_container_id, set()).add(row.batch_metadata_sha256)
    matrices = {}
    for batch_id, digests in sorted(batches.items()):
        (digest,) = digests
        stored = d["derived"].load(batch_id)
        before = derived_store._encode(derived_store._parse(stored.manifest)["metadata"])
        assert hashlib.sha256(before).hexdigest() == digest
        matrices[batch_id] = embedding_batch_store.load(d["derived"], batch_id, before).matrix
    assert len(data.partitions) == 1
    (partition,) = data.partitions
    rows_sorted = sorted(
        (row for row in data.row_map.rows if row.partition_id == partition.partition_id),
        key=lambda row: row.partition_row,
    )
    assert len(rows_sorted) == partition.dense.row_count
    held = raw_snapshot_dense.parse(
        partition.dense.container_bytes,
        partition.dense.container_sha256,
        partition.dense.row_count,
    )
    for position, row in enumerate(rows_sorted):
        assert held.matrix[position].tobytes(order="C") == matrices[
            row.batch_container_id
        ][row.batch_row].tobytes(order="C")


def fixed_authority_provider():
    """The same fixed query authority provider for both normal pinned
    query entry points: the fixed epoch and the fixture's grants,
    with no restrictions and no unavailable partitions, at every
    boundary.  It grants no query authority of its own (supplied
    policy provider only)."""
    authority = raw_snapshot_query.QueryAuthority(AUTHORITY_EPOCH, GRANTS_OK, None, ())

    def provider(boundary, admission):
        return authority

    return provider


@contextmanager
def held_pair_view(d, pair, *, deadline_s=HELD_ACQUIRE_DEADLINE_S):
    """Reusable test-local held pair view for the succeeding normal
    comparison witness: borrows the fixture's already-open stores and
    the two real separate generation-one roots with their selected
    snapshot IDs, and yields the two actual independently owned
    expected ID-and-generation pin owner objects plus the same fixed
    query authority provider for both.  One bounded monotonic
    deadline is shared by both acquisitions; each created owner is
    entered once through its existing PinOwner context before its
    expected acquisition, so both owners are closed through that
    context on partial setup, ordinary finish and failure with
    independent close attempts, and both created owners get a close
    attempt even when one acquisition raises with cleanup pending.
    The fixture's
    resolved original owner declarations,
    grants, restrictions, template and current synthetic policy are
    used for the enriched family.  All new code stays test-local."""
    provider = fixed_authority_provider()
    end = time.monotonic() + deadline_s
    raw_owner = raw_snapshot_pin.PinOwner()
    with ExitStack() as stack:
        # Each created owner is entered once through its existing
        # PinOwner context before its expected acquisition, so each
        # close runs through that same context.
        stack.enter_context(raw_owner)
        raw_owner._acquire_expected_selected_data(
            d["store"],
            d["derived"],
            str(pair["raw_root"]),
            pair["raw_pub"].snapshot_id,
            1,
            end=end,
        )
        enriched_owner = raw_snapshot_pin.PinOwner()
        stack.enter_context(enriched_owner)
        enriched_owner._acquire_expected_enriched_selected_data(
            d["store"],
            d["derived"],
            str(pair["snapshot_root"]),
            pair["final"].snapshot_id,
            1,
            end=end,
            owners=_owners(d),
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=POLICY,
            policy_observation=lambda: POLICY,
        )
        yield raw_owner, enriched_owner, provider


def check_score(score, gold, ranking, observed_rank):
    """The scored check against the independent bounded oracle."""
    positive = bool(gold)
    assert (
        score.input_origin,
        score.qualification,
        score.relevance_unit,
    ) == ("SUPPLIED_UNVERIFIED", "NOT_QUALIFIED", "SUPPLIED_UNIT_ID")
    assert score.formula_version == "supplied-rank-metrics-v1"
    assert score.input_fingerprint == _fingerprint(
        b"slaif-supplied-rank-query-v1\n",
        dict(
            query_id=score.query_id,
            gold=[list(pair) for pair in gold],
            ranking=list(ranking),
            cutoffs=list(CUTOFFS),
        ),
    )
    assert score.positive_gold_count == int(positive)
    assert score.ranking_count == len(ranking)
    assert tuple(value.k for value in score.at_k) == CUTOFFS
    rows = oracle_query(gold, ranking, CUTOFFS)
    for value, row in zip(score.at_k, rows, strict=True):
        assert value.returned_at_k == min(value.k, len(ranking))
        assert value.relevant_returned == row["relevant"]
        assert row["denominator"] == score.positive_gold_count
        if not positive:
            assert (value.recall, value.reciprocal_rank, value.ndcg) == (None, None, None)
            assert (value.dcg, value.idcg, value.undefined_reason) == (
                0,
                0,
                "UNDEFINED_EMPTY_POSITIVE_GOLD",
            )
            continue
        assert value.undefined_reason is None
        _close(value.dcg, row["dcg"])
        _close(value.idcg, row["idcg"])
        _close(value.recall, row["recall"])
        _close(value.reciprocal_rank, row["reciprocal_rank"])
        _close(value.ndcg, row["ndcg"])
        if row["hit_position"] is None:
            continue
        assert row["hit_position"] <= value.k and observed_rank == row["hit_position"]


def test_matched_evaluation_fixture(dual, tmp_path, monkeypatch):  # noqa: F811
    d = dual
    span, gold_chunk = derive_gold(d)
    bundles_by_revision = {
        d["bundles"][key].revision.revision_id: d["bundles"][key] for key in ("a", "c")
    }
    original_chunk_bytes = {
        _original_json(
            next(
                c for c in d["bundles"][key].chunks if c.chunk_id == d["targets"][key].chunk_id
            ).model_dump(mode="json")
        )
        for key in ("a", "c")
    }
    # The approved gold binds exactly the bundle of the first document.
    bundle_ids = tuple(
        row.bundle_container_id
        for row in d["wire_rows"]
        if row.revision_id == d["journeys"]["a"]["rev_a"].revision_id
    )
    assert len(bundle_ids) == 1
    dataset = text_evaluation_dataset.admit(dataset_bytes(span))
    assert (dataset.case_count, dataset.held_out_count, dataset.synthetic_count) == (2, 2, 2)
    assert (dataset.gold_atom_count, dataset.qualification, dataset.split_status) == (
        1,
        "NOT_QUALIFIED",
        "STRUCTURAL_ONLY",
    )
    cases = {case.case_id: case for case in dataset.cases}
    assert tuple(cases) == COHORT
    for case in cases.values():
        assert case.scope == text_evaluation_dataset.DeclaredScope(
            tuple(EFFECTIVE_SCOPE["corpora"]),
            tuple(EFFECTIVE_SCOPE["versions"]),
            tuple(EFFECTIVE_SCOPE["labels"]),
        )
    positive = cases["m1"]
    assert (positive.answerability, positive.modality) == ("answerable", "text")
    assert positive.requirements[0].grade == GRADE
    assert cases["m2"].answerability == "unanswerable" and not cases["m2"].requirements
    bound = text_evaluation_gold_binding.bind(
        d["store"], d["derived"], dataset.canonical_bytes, bundle_ids, deadline_ms=30000
    )
    assert bound.source_binding_status == "ORIGINALS_REVALIDATED_AT_BIND_TIME"
    assert (bound.case_count, bound.gold_atom_occurrences, bound.distinct_atom_count) == (
        2,
        1,
        1,
    )
    (binding,) = bound.bindings
    assert (
        binding.revision_id,
        binding.extraction_id,
        binding.block_id,
        binding.start,
        binding.end,
        binding.text_sha256,
    ) == span
    assert binding.bundle_ids == bundle_ids
    (observation,) = bound.observations
    assert (observation.revision_id, observation.extraction_id) == (span[0], span[1])
    assert observation.bundle_id == bundle_ids[0]
    bundle_a = d["bundles"]["a"]
    assert provenance_records.reader_allows(bundle_a.scope, GRANTS_OK, None)
    scope_json = bundle_a.scope.model_dump(mode="json")
    assert (
        (scope_json["corpus"],),
        (scope_json["version"],),
        tuple(scope_json["labels"]),
    ) == (
        tuple(EFFECTIVE_SCOPE["corpora"]),
        tuple(EFFECTIVE_SCOPE["versions"]),
        tuple(EFFECTIVE_SCOPE["labels"]),
    )
    encoder, token, inv = resident_encoder(d, tmp_path, monkeypatch)
    with encoder:
        # The actual tokenizer bytes are the admitted artifact identity.
        assert token.sha256 == d["defs"][1].sha256
        queries = {}
        for case_id in COHORT:
            queries[case_id] = encoder.encode_query(QUESTIONS[case_id])
        first = queries["m1"]
        space = first.space_id
        model = first.definition_fingerprint
        execution = first.execution_fingerprint.removeprefix("sha256:")
        for query in queries.values():
            assert (
                query.space_id,
                query.definition_fingerprint,
                query.execution_fingerprint,
                query.query_policy_id,
            ) == (space, model, "sha256:" + execution, first.query_policy_id)
            assert query.payload_sha256 == hashlib.sha256(query.payload).hexdigest()
        pair = build_pair(
            d, tmp_path, space, model, execution, first.query_policy_id, inv
        )
        verified, raw_catalog = pair["verified"], pair["raw_catalog"]
        raw_core = json.loads(raw_catalog.core_bytes)
        enriched_core = json.loads(verified.core_bytes)
        # The actual tokenizer and resident query execution identities
        # are bound into both physical manifests.
        for core in (raw_core, enriched_core):
            assert core["embedding"]["space_id"] == space
            assert core["embedding"]["definition_fingerprint"] == model
            assert core["embedding"]["query_policy_fingerprint"] == first.query_policy_id
            assert core["embedding"]["query_execution_fingerprint"] == execution
        dependencies = json.loads(pair["enriched_metadata"])["dependencies"]
        assert dependencies["tokenizer_sha256"] == d["defs"][1].sha256
        assert dependencies["inventory_id"] == inv.inventory_id
        assert raw_core["validation"]["state"] == "passed"
        assert enriched_core["validation"] == dict(
            state="passed",
            validator_fingerprint=raw_snapshot_publication.ENRICHED_VERIFICATION_FINGERPRINT,
        )
        assert raw_core["validation"]["validator_fingerprint"] != enriched_core[
            "validation"
        ]["validator_fingerprint"]
        # The distinct expected selections over the common original
        # projection.
        assert verified.snapshot_id != raw_catalog.snapshot_id
        assert verified.catalog_id != raw_catalog.catalog_id
        assert verified.core_bytes != raw_catalog.core_bytes
        assert (raw_catalog.revisions, raw_catalog.dependencies, raw_catalog.blocks) == (
            verified.revisions,
            verified.dependencies,
            verified.blocks,
        )
        raw_evidence = {(r.chunk_bytes, r.source_bytes, r.scope_bytes) for r in raw_catalog.rows}
        enriched_evidence = {(r.chunk_bytes, r.source_bytes, r.scope_bytes) for r in verified.rows}
        assert len(raw_evidence) == len(enriched_evidence) == 2
        assert raw_evidence == enriched_evidence
        assert raw_core["representation_policy_fingerprint"] != enriched_core[
            "representation_policy_fingerprint"
        ]
        # The exact original, scope and chunk correspondence, derived
        # independently from the actual original store on both sides.
        for catalog_obj in (raw_catalog, verified):
            for row in catalog_obj.rows:
                decl = json.loads(row.declaration_bytes)
                bundle = bundles_by_revision[decl["revision_id"]]
                chunk = next(c for c in bundle.chunks if c.chunk_id == decl["chunk_id"])
                assert row.chunk_bytes == _original_json(chunk.model_dump(mode="json"))
                assert row.source_bytes == _original_json(
                    bundle.revision.source.model_dump(mode="json")
                )
                assert row.scope_bytes == _original_json(bundle.scope.model_dump(mode="json"))
                if decl["chunk_id"] == gold_chunk:
                    assert row.scope_bytes == _original_json(
                        bundle_a.scope.model_dump(mode="json")
                    )
        # The reusable held pair view for the succeeding normal
        # comparison witness: one context-manager use over the
        # fixture stores and the two real separate generation-one
        # roots.
        raw_pointer_before = (pair["raw_root"] / "current.json").read_bytes()
        enriched_pointer_before = (pair["snapshot_root"] / "current.json").read_bytes()
        assert raw_pointer_before == pair["raw_selection"].pointer.pointer_bytes
        assert enriched_pointer_before == (
            pair["enriched_selection"].pointer.pointer_bytes
        )
        with held_pair_view(d, pair) as (raw_owner, enriched_owner, provider):
            # Two actual independently owned owners over the borrowed
            # stores and the distinct family routes.
            assert raw_owner is not enriched_owner
            assert (raw_owner.originals, enriched_owner.originals) == (
                d["store"],
                d["store"],
            )
            assert (raw_owner.derived, enriched_owner.derived) == (
                d["derived"],
                d["derived"],
            )
            assert (raw_owner.op.path, enriched_owner.op.path) == (
                str(pair["raw_root"]),
                str(pair["snapshot_root"]),
            )
            assert (raw_owner.op.kind, enriched_owner.op.kind) == (
                "raw-snapshot-selection-data-v1",
                "enriched-snapshot-selection-data-v1",
            )
            assert (raw_owner.state, enriched_owner.state) == ("ACTIVE", "ACTIVE")
            # The same fixed query authority provider for both.
            fixed_authority = provider("before_encode", None)
            assert (
                fixed_authority.epoch,
                fixed_authority.grants,
                fixed_authority.restrictions,
                fixed_authority.unavailable_partitions,
            ) == (AUTHORITY_EPOCH, GRANTS_OK, None, ())
            raw_pointer = raw_owner.value.pointer
            raw_data = raw_owner.value.data
            enriched_pointer = enriched_owner.value.pointer
            enriched_data = enriched_owner.value.data
            # Each physical held view has the exact selected identity.
            assert (
                raw_pointer.snapshot_id,
                raw_pointer.generation,
                raw_pointer.core_sha256,
            ) == (pair["raw_pub"].snapshot_id, 1, pair["raw_pub"].snapshot_id[7:])
            assert raw_data.snapshot_id == pair["raw_pub"].snapshot_id
            assert raw_data.core_bytes == raw_catalog.core_bytes
            assert (
                enriched_pointer.snapshot_id,
                enriched_pointer.generation,
                enriched_pointer.core_sha256,
            ) == (
                pair["final"].snapshot_id,
                1,
                pair["final"].snapshot_id[7:],
            )
            assert enriched_data.snapshot_id == pair["final"].snapshot_id
            assert enriched_data.core_bytes == verified.core_bytes
            # The two distinct family pointers, matching the durable
            # current pointer files.
            assert raw_pointer.pointer_bytes != enriched_pointer.pointer_bytes
            assert json.loads(raw_pointer.pointer_bytes)["kind"] == (
                "raw-snapshot-selection-data-v1"
            )
            assert json.loads(enriched_pointer.pointer_bytes)["kind"] == (
                "enriched-snapshot-selection-data-v1"
            )
            assert raw_pointer.pointer_bytes == raw_pointer_before
            assert enriched_pointer.pointer_bytes == enriched_pointer_before
            # The same existing source-backed row and scope
            # projection on both physical held views; each family's
            # stored embedding batches resolve against that
            # family's own held evidence.
            assert _source_projection(raw_data) == _source_projection(enriched_data)
            _resolve_family_batches(d, raw_data)
            _resolve_family_batches(d, enriched_data)
            held_enriched_evidence = {
                (bound.chunk_bytes, bound.source_bytes, bound.scope_bytes)
                for part in enriched_data.partitions
                for bound in part.bound_rows
            }
            assert held_enriched_evidence == raw_evidence == enriched_evidence
            # The fixed entry's exact refusal witness: the raw family
            # owner on the enriched slot refuses with the fixed
            # content-free boundary before any policy call, encoder
            # start or revalidation, with both held owners still
            # ACTIVE.
            witness_boundaries = []

            def witness_provider(boundary, admission):
                witness_boundaries.append(boundary)
                return provider(boundary, admission)

            with pytest.raises(contextual_comparison.ComparisonError) as crossed:
                contextual_comparison._pinned_pair_comparison(
                    d["store"],
                    d["derived"],
                    str(pair["raw_root"]),
                    raw_owner,
                    str(tmp_path / "matched-enriched-crossed"),
                    raw_owner,
                    None,
                    dataset_bytes(span),
                    bundle_ids,
                    witness_provider,
                )
            assert crossed.value.args == ("comparison paired result refused",)
            assert witness_boundaries == []
            assert (raw_owner.state, enriched_owner.state) == ("ACTIVE", "ACTIVE")
            # The normal paired entry over these same held resources,
            # the canonical dataset bytes, the original source-backed
            # gold bundles and the fixed current policy: no direct
            # ranks and no supplied scores are inputs.
            paired = contextual_comparison._pinned_pair_comparison(
                d["store"],
                d["derived"],
                str(pair["raw_root"]),
                raw_owner,
                str(pair["snapshot_root"]),
                enriched_owner,
                encoder,
                dataset_bytes(span),
                bundle_ids,
                provider,
                dense_k=SEARCH_K,
                lexical_k=SEARCH_K,
                partition_cap=SEARCH_K,
                k=SEARCH_K,
                cutoffs=PAIRED_CUTOFFS,
                deadline_ms=PAIRED_ENTRY_DEADLINE_MS,
            )
            # The distinct family identities and the common source
            # identity, verified against the independently loaded
            # family catalogs.
            assert type(paired) is contextual_comparison._PairedComparisonResult
            assert paired.common_source_id == contextual_comparison._common_source_identity(
                raw_catalog, verified
            )
            assert paired.raw_snapshot_id == pair["raw_pub"].snapshot_id
            assert paired.enriched_snapshot_id == pair["final"].snapshot_id
            assert paired.raw_snapshot_id != paired.enriched_snapshot_id
            assert paired.raw_catalog_id == raw_catalog.catalog_id
            assert paired.enriched_catalog_id == verified.catalog_id
            assert paired.raw_catalog_id != verified.catalog_id
            assert (paired.dataset_id, paired.split_id) == (
                dataset.dataset_id,
                dataset.split_id,
            )
            assert paired.dataset_sha256 == hashlib.sha256(
                dataset.canonical_bytes
            ).hexdigest()
            assert paired.gold_binding_id == bound.binding_id
            assert (paired.query_execution_fingerprint, paired.policy_epoch) == (
                execution,
                AUTHORITY_EPOCH,
            )
            assert (
                paired.execution_origin,
                paired.authorization_status,
                paired.qualification,
            ) == ("SUPPLIED_UNVERIFIED", "SUPPLIED_POLICY_PROVIDER_ONLY", "NOT_QUALIFIED")
            # The admitted effective case scope (not the broader outer
            # grant) is the authority both paths served under.
            effective = provenance_records.Grants(
                schema_version=1,
                corpora=tuple(EFFECTIVE_SCOPE["corpora"]),
                versions=tuple(EFFECTIVE_SCOPE["versions"]),
                labels=tuple(EFFECTIVE_SCOPE["labels"]),
            )
            scope_grants, scope_restrictions = raw_lexical_search._authority(
                effective, None
            )
            case_scope_sha = raw_lexical_search._authority_hash(
                scope_grants, scope_restrictions
            )
            outer_grants, outer_restrictions = raw_lexical_search._authority(
                GRANTS_OK, None
            )
            outer_sha = raw_lexical_search._authority_hash(
                outer_grants, outer_restrictions
            )
            assert case_scope_sha != outer_sha
            # The exact case order, the per-case payload
            # correspondence and the per-case admitted scope
            # authority.
            assert tuple(case[0] for case in paired.cases) == COHORT
            for entry in paired.cases:
                assert entry[2] == queries[entry[0]].payload_sha256
                assert entry[3] == case_scope_sha
            assert (paired.cases[0][1], paired.cases[1][1]) == (
                ((gold_chunk, GRADE),),
                (),
            )
            for entry in paired.cases:
                raw_ranking, enriched_ranking = entry[4], entry[5]
                assert raw_ranking == enriched_ranking
                assert len(raw_ranking) == SEARCH_K
                assert len(set(raw_ranking)) == SEARCH_K
                assert set(raw_ranking) == {
                    d["targets"]["a"].chunk_id,
                    d["targets"]["c"].chunk_id,
                }
            # Stable comparison identity under the same evidence: the
            # domain-separated paired result ID recomputes from the
            # admitted experiment inputs.
            assert contextual_comparison._paired_result_identity(
                paired.common_source_id,
                paired.raw_snapshot_id,
                paired.enriched_snapshot_id,
                paired.raw_catalog_id,
                paired.enriched_catalog_id,
                dataset,
                bound,
                list(paired.cases),
                paired.query_execution_fingerprint,
                paired.policy_epoch,
                (SEARCH_K, SEARCH_K, SEARCH_K, SEARCH_K),
                PAIRED_CUTOFFS,
                paired.raw_aggregate,
                paired.enriched_aggregate,
            ) == paired.paired_result_id
        # Both lifetimes close and the two current pointer files
        # retain their exact bytes.
        assert (raw_owner.state, enriched_owner.state) == ("CLOSED", "CLOSED")
        assert (pair["raw_root"] / "current.json").read_bytes() == raw_pointer_before
        assert (pair["snapshot_root"] / "current.json").read_bytes() == (
            enriched_pointer_before
        )
        by_chunk = {
            json.loads(r.declaration_bytes)["chunk_id"]: r for r in raw_catalog.rows
        }
        enriched_by_chunk = {
            json.loads(r.declaration_bytes)["chunk_id"]: r for r in verified.rows
        }
        assert set(by_chunk) == set(enriched_by_chunk) == {
            d["targets"]["a"].chunk_id,
            d["targets"]["c"].chunk_id,
        }
        for chunk_id in by_chunk:
            raw_decl = json.loads(by_chunk[chunk_id].declaration_bytes)
            enriched_decl = json.loads(enriched_by_chunk[chunk_id].declaration_bytes)
            assert raw_decl["representation_id"] != enriched_decl["representation_id"]
            assert by_chunk[chunk_id].rendered_bytes != enriched_by_chunk[
                chunk_id
            ].rendered_bytes
        observed = {}
        variant_cases = {"raw": [], "enriched": []}
        for case_id in COHORT:
            query = queries[case_id]
            question = QUESTIONS[case_id]
            gold = ((gold_chunk, GRADE),) if case_id == "m1" else ()
            results = {
                "raw": raw_hybrid_search.search(
                    d["store"],
                    d["derived"],
                    str(pair["raw_root"]),
                    pair["raw_pub"].snapshot_id,
                    question,
                    query.payload,
                    query_space_id=space,
                    query_definition_fingerprint=model,
                    query_policy_id=query.query_policy_id,
                    query_execution_fingerprint=execution,
                    grants=GRANTS_OK,
                    dense_k=SEARCH_K,
                    lexical_k=SEARCH_K,
                    partition_cap=SEARCH_K,
                    k=SEARCH_K,
                ),
                "enriched": raw_hybrid_search.search_enriched(
                    verified,
                    question,
                    query.payload,
                    query_space_id=space,
                    query_definition_fingerprint=model,
                    query_policy_id=query.query_policy_id,
                    query_execution_fingerprint=execution,
                    grants=GRANTS_OK,
                    dense_k=SEARCH_K,
                    lexical_k=SEARCH_K,
                    partition_cap=SEARCH_K,
                    k=SEARCH_K,
                ),
            }
            # One admitted synthetic CPU query payload per case,
            # consumed by both rankers.
            assert results["raw"].query_id != results["enriched"].query_id
            assert (
                results["raw"].authority_sha256 == results["enriched"].authority_sha256
            )
            for name, result in results.items():
                catalog_obj = raw_catalog if name == "raw" else verified
                assert (result.snapshot_id, result.catalog_id) == (
                    catalog_obj.snapshot_id,
                    catalog_obj.catalog_id,
                )
                assert result.query_payload_sha256 == query.payload_sha256
                assert result.query_text_sha256 == hashlib.sha256(
                    question.encode("utf-8")
                ).hexdigest()
                assert (result.query_origin, result.qualification) == (
                    "SUPPLIED_UNVERIFIED",
                    "NOT_QUALIFIED",
                )
                assert (result.dense.eligible, result.dense.returned) == (2, 2)
                assert (result.lexical.eligible, result.fusion.returned) == (2, 2)
                assert (
                    result.fusion.dense_status,
                    result.fusion.lexical_status,
                    result.fusion.degraded,
                ) == ("COMPLETE", "COMPLETE", False)
                assert (
                    result.fusion.ranking_origin,
                    result.fusion.qualification,
                ) == ("SUPPLIED_UNVERIFIED", "NOT_QUALIFIED")
                # The observed paired values, preserved verbatim; the
                # constant synthetic dense vectors tie by construction.
                observed.setdefault(case_id, {})[name] = dict(
                    query_id=result.query_id,
                    dense=[(h.chunk_id, h.rank, repr(h.score)) for h in result.dense.hits],
                    lexical=[(h.chunk_id, h.rank, repr(h.score)) for h in result.lexical.hits],
                    fusion=[
                        (h.chunk_id, h.rank, repr(h.score), h.dense_rank, h.lexical_rank)
                        for h in result.fusion.hits
                    ],
                )
                assert len({h.score for h in result.dense.hits}) == 1
                ranking = tuple(h.chunk_id for h in result.fusion.hits)
                assert len(set(ranking)) == 2
                assert set(ranking) == {
                    d["targets"]["a"].chunk_id,
                    d["targets"]["c"].chunk_id,
                }
                assert {h.original_chunk_bytes for h in result.fusion.hits} == (
                    original_chunk_bytes
                )
                score = metrics.score_query(
                    result.query_id, gold, ranking, cutoffs=CUTOFFS
                )
                assert score.query_id == result.query_id
                observed_rank = (
                    next(
                        h.rank
                        for h in result.fusion.hits
                        if h.chunk_id == gold_chunk
                    )
                    if gold
                    else None
                )
                check_score(score, gold, ranking, observed_rank)
                observed[case_id][name]["gold_rank"] = observed_rank
                variant_cases[name].append((result.query_id, gold, ranking))
        aggregates = {}
        for name in ("raw", "enriched"):
            cases_sorted = tuple(sorted(variant_cases[name], key=lambda item: item[0]))
            aggregate = metrics.aggregate(cases_sorted, cutoffs=CUTOFFS)
            aggregates[name] = aggregate
            assert (
                aggregate.input_origin,
                aggregate.qualification,
                aggregate.relevance_unit,
            ) == ("SUPPLIED_UNVERIFIED", "NOT_QUALIFIED", "SUPPLIED_UNIT_ID")
            assert aggregate.formula_version == "supplied-rank-metrics-v1"
            assert aggregate.input_fingerprint == _fingerprint(
                b"slaif-supplied-rank-aggregate-v1\n",
                dict(
                    cases=[
                        [query_id, [list(pair) for pair in gold], list(ranking)]
                        for query_id, gold, ranking in cases_sorted
                    ],
                    cutoffs=list(CUTOFFS),
                ),
            )
            assert (
                aggregate.total_queries,
                aggregate.defined_queries,
                aggregate.undefined_empty_gold_queries,
            ) == (2, 1, 1)
            assert tuple(q.query_id for q in aggregate.query_results) == tuple(
                item[0] for item in cases_sorted
            )
            for query, (query_id, gold, ranking) in zip(
                aggregate.query_results, cases_sorted, strict=True
            ):
                assert query.query_id == query_id
                case_id = COHORT[0] if gold else COHORT[1]
                check_score(query, gold, ranking, observed[case_id][name]["gold_rank"])
            oracle_rows = oracle_aggregate(cases_sorted, CUTOFFS)
            for item, row in zip(aggregate.at_k, oracle_rows, strict=True):
                assert (
                    item.total_queries,
                    item.defined_queries,
                    item.undefined_empty_gold_queries,
                ) == (row["total"], row["defined"], row["undefined"])
                _close(item.mean_recall, row["mean_recall"])
                _close(item.mrr, row["mrr"])
                _close(item.mean_ndcg, row["mean_ndcg"])
        # The normal paired entry results against the independent
        # fixture oracle and the direct structural run: the entry
        # ranking of each family is the fused order of the same fixed
        # rankers at the same fixed k, the per-case denominators are
        # verified separately, and the paired family difference is
        # measured field by field.
        for case_id in COHORT:
            entry = next(case for case in paired.cases if case[0] == case_id)
            case_gold = ((gold_chunk, GRADE),) if case_id == COHORT[0] else ()
            assert entry[1] == case_gold
            assert entry[4] == entry[5]
            for name in ("raw", "enriched"):
                direct_order = tuple(
                    hit[0] for hit in observed[case_id][name]["fusion"]
                )
                assert tuple(entry[4 if name == "raw" else 5]) == direct_order
        for name, aggregate in (
            ("raw", paired.raw_aggregate),
            ("enriched", paired.enriched_aggregate),
        ):
            by_query = {q.query_id: q for q in aggregate.query_results}
            assert tuple(by_query) == COHORT
            # The positive denominator and the empty-gold
            # denominator, verified separately.
            assert by_query[COHORT[0]].positive_gold_count == 1
            assert by_query[COHORT[1]].positive_gold_count == 0
            assert (
                aggregate.total_queries,
                aggregate.defined_queries,
                aggregate.undefined_empty_gold_queries,
            ) == (2, 1, 1)
            oracle_cases = [
                (case[0], case[1], list(case[4 if name == "raw" else 5]))
                for case in paired.cases
            ]
            oracle_rows = oracle_aggregate(oracle_cases, PAIRED_CUTOFFS)
            for item, row in zip(aggregate.at_k, oracle_rows, strict=True):
                assert (
                    item.total_queries,
                    item.defined_queries,
                    item.undefined_empty_gold_queries,
                ) == (row["total"], row["defined"], row["undefined"])
                _close(item.mean_recall, row["mean_recall"])
                _close(item.mrr, row["mrr"])
                _close(item.mean_ndcg, row["mean_ndcg"])
                # The small structural fixture cutoffs 1 and 2 as
                # additional assertions: the entry's per-k values
                # equal the direct structural run at the same k.
                if item.k in CUTOFFS:
                    direct_item = aggregates[name].at_k[CUTOFFS.index(item.k)]
                    assert direct_item.k == item.k
                    _close(item.mean_recall, direct_item.mean_recall)
                    _close(item.mrr, direct_item.mrr)
                    _close(item.mean_ndcg, direct_item.mean_ndcg)
            for q in aggregate.query_results:
                case_row = next(
                    case for case in paired.cases if case[0] == q.query_id
                )
                gold = case_row[1]
                ranking = list(case_row[4 if name == "raw" else 5])
                rows = oracle_query(gold, ranking, PAIRED_CUTOFFS)
                for value, row in zip(q.at_k, rows, strict=True):
                    assert value.returned_at_k == min(value.k, len(ranking))
                    assert value.relevant_returned == row["relevant"]
                    assert row["denominator"] == q.positive_gold_count
                    if not gold:
                        assert (value.recall, value.reciprocal_rank, value.ndcg) == (
                            None,
                            None,
                            None,
                        )
                        assert (
                            value.dcg,
                            value.idcg,
                            value.undefined_reason,
                        ) == (0, 0, "UNDEFINED_EMPTY_POSITIVE_GOLD")
                        continue
                    assert value.undefined_reason is None
                    _close(value.dcg, row["dcg"])
                    _close(value.idcg, row["idcg"])
                    _close(value.recall, row["recall"])
                    _close(value.reciprocal_rank, row["reciprocal_rank"])
                    _close(value.ndcg, row["ndcg"])
        # The paired difference: the measured family metrics over
        # this fixture are exactly equal, field by field, with the
        # ranked rows equal per case.
        assert asdict(paired.raw_aggregate) == asdict(paired.enriched_aggregate)
    receipt_cases = []
    for case_id in COHORT:
        case_gold = ((gold_chunk, GRADE),) if case_id == COHORT[0] else ()
        entry = dict(case_id=case_id)
        for name in ("raw", "enriched"):
            entry[name] = dict(
                query_id=observed[case_id][name]["query_id"],
                ranking=[
                    entry[0] for entry in observed[case_id][name]["fusion"]
                ],
                gold=[list(pair) for pair in case_gold],
                dense=observed[case_id][name]["dense"],
                lexical=observed[case_id][name]["lexical"],
                fusion=observed[case_id][name]["fusion"],
            )
        receipt_cases.append(entry)
    receipt = dict(
        lane=LANE,
        cohort=list(COHORT),
        cutoffs=list(CUTOFFS),
        budget=BUDGET,
        gold_chunk=gold_chunk,
        cases=receipt_cases,
        aggregate={
            name: [
                dict(
                    k=item.k,
                    mean_recall=repr(item.mean_recall),
                    mrr=repr(item.mrr),
                    mean_ndcg=repr(item.mean_ndcg),
                    total=item.total_queries,
                    defined=item.defined_queries,
                    undefined=item.undefined_empty_gold_queries,
                )
                for item in aggregates[name].at_k
            ]
            for name in ("raw", "enriched")
        },
    )
    print(
        "matched evaluation fixture",
        pair["raw_pub"].snapshot_id,
        pair["final"].snapshot_id,
        dataset.dataset_id,
        bound.binding_id,
        " ".join(queries[case_id].payload_sha256 for case_id in COHORT),
        flush=True,
    )
    print(
        "metric receipt " + _canonical(receipt).decode("ascii"),
        flush=True,
    )
    paired_receipt = {
        "cohort": [
            [
                case_id,
                [list(gold_pair) for gold_pair in case_gold],
                case_payload_sha256,
                case_authority_sha256,
                list(raw_ranking),
                list(enriched_ranking),
            ]
            for (
                case_id,
                case_gold,
                case_payload_sha256,
                case_authority_sha256,
                raw_ranking,
                enriched_ranking,
            ) in paired.cases
        ],
        "common_source": paired.common_source_id,
        "cutoff": list(PAIRED_CUTOFFS),
        "dataset": paired.dataset_id,
        "enriched": asdict(paired.enriched_aggregate),
        "enriched_catalog": paired.enriched_catalog_id,
        "enriched_snapshot": paired.enriched_snapshot_id,
        "gold_binding": paired.gold_binding_id,
        "paired_result": paired.paired_result_id,
        "policy_epoch": paired.policy_epoch,
        "qualification": paired.qualification,
        "query_execution": paired.query_execution_fingerprint,
        "raw": asdict(paired.raw_aggregate),
        "raw_catalog": paired.raw_catalog_id,
        "raw_snapshot": paired.raw_snapshot_id,
        "split": paired.split_id,
    }
    print(
        "normal paired metric receipt " + _canonical(paired_receipt).decode("ascii"),
        flush=True,
    )
    print(
        "phases=dataset:1,gold_bind:1,pair:1,selection:2,encode:2,rank:4,"
        "score_query:4,aggregate:2,oracle_query:8,held_pin:2,"
        "crossed_refusal:1,paired_entry:1,paired_oracle:6"
    )
