"""Private fixed checks for the controlled raw-versus-enriched
comparison (OAP PAR-011-COMPARISON-SOURCE-BINDING-A and
PAR-011-COMPARISON-EXPERIMENT-A).

This module is under construction and does not expose a product
interface: it carries no ``__all__`` and three module-private
entries.  ``_common_source_identity`` is the fixed original-source
check, which the dependent paired comparison reuses by in-package
import; ``_common_experiment_identity`` is its companion for the
fixed experiment declaration; ``_pinned_pair_comparison`` is the
normal private fixed comparison entry over the actual held raw and
enriched owners, one opened resident CPU encoder and the admitted
held-out case sequence, which the dependent multi-case oracle reuses
by in-package import.

The check is variant-neutral: it projects the common original-side
fields from the already admitted core and row-map bytes with bounded
structural checks, without calling the raw-only format validators, so a
future verified enriched catalog is judged on the same original-side
content.  It establishes the common canonical content identity from the
verified revision/source/dependency and block bytes, the actual original
chunks with their multiplicities, the fixed chunk policy and the relevant
active/withdrawn membership, compares the exact canonical projections
and returns only the common content ID, refusing on divergence with the
fixed content-free error.

A nominal ``Catalog`` or the exact verified enriched carrier
``EnrichedCatalog`` can be constructed without owner admission; only
the upstream owner admission (snapshot-path admission and the verified
catalog load) supplies trust.  This check is internal consistency
evidence after admitted ownership: it neither grants eligibility nor
sets effective scope equality.  Variant policy, representation ID,
rendered text, vectors and terms can legitimately differ between the
compared artifacts.  Selection generation and expected pin admission
remain per artifact.  No pair selection transaction is performed.

The companion check is a private structural check after upstream
admission: holding extraction and chunking fixed is the existing
source checker; it holds the question set, split, ordered cohort,
query inputs and declared judgment protocol fixed.  For each variant
side it runs the existing evaluation-plan admission against the actual
admitted dataset and split, binds each selected record to the exact
admitted case value through the ordered cohort walk, re-derives the
preflight selection label and derives the producer query records
through the existing ``_expected_queries`` and ``_plan_query_record``.
The declared dataset and split, the ordered
cohort, the selection, the fixed judgments, cutoffs and the existing
protocol, unknown-grade and overlap policies, and the question,
payload, original/effective authority, space, definition, policy,
execution and case fields must agree exactly; any divergence is
refused with the fixed content-free error.  It returns only the
canonical domain-separated common-experiment identity.  Plan,
snapshot, catalog and generation identifiers and the snapshot-bound
query identifiers are variant-bound by the existing identity formulas,
are never equated across artifacts and are not treated as authority;
each artifact keeps its own per-artifact verification need.  The
result carries no raw questions, vectors, traces or private payloads
and grants no eligibility, ranking, authorship, rights or
current-read authority.  No selector, atomic pair operation, actual
score, new parser or normal CLI change.

The paired entry is the normal composition over admitted evidence:
it borrows the independently held expected-generation raw and
enriched owners, the actual stores and the exact opened resident CPU
encoder, verifies both family catalog identities and the common
closed original evidence before comparing (the existing checked
source identity over the loaded catalogs, plus the explicit row-by-row
binding of the current authorized original row scope across the two
actual catalogs, which the legacy projection does not cover), and
runs the fixed normal raw and retained enriched query paths across
the same bounded admitted held-out case sequence.  It requires the
matching actual query payload digests, encoder declaration,
effective scope, query text, caps and current policy across both
paths while each family keeps its distinct snapshot, catalog and
query identity and the fused original source citations agree.  It
admits the fixed gold from canonical dataset bytes revalidated
against the shared verified originals, requires every declared gold
requirement to have an exact common grounding readable in the
admitted case scope before the case's queries dispatch, grounds the
judged and ranked original chunk IDs in both actual catalog
projections, and binds each family's actual hybrid query identity to
the fixed ranker identity of its own query domain over the expected
catalog, the admitted encoder declaration, the actual per-case
payload and authority and the common experiment settings.  It scores
each side with the existing bounded rank metrics (preserving undefined
values and ties) and binds the deterministic paired result to the
common source and admitted experiment inputs.  A detached catalog,
provided ranking or score supplies no authority: the entry neither
grants eligibility, ranking, authorship, rights or current-read
authority, and every missing, inconsistent or stale paired evidence
is refused with the fixed content-free error before a report can
leave.  The variant query identity domains stay per family and are
never equated across artifacts.  No selector, atomic pair operation,
public benchmark documentation, new parser or normal CLI change; the
final public benchmark documentation remains with the full measured
witness.
"""

import hashlib
import time
import math
import json
import re
from collections import Counter
from dataclasses import dataclass, fields

from . import raw_snapshot_catalog, schema

_MESSAGE = "comparison source identity refused"
_EXPERIMENT_MESSAGE = "comparison experiment identity refused"
_ADMISSION_DEADLINE_MS = 30000

_MAX_ROWS = 4096
_MAX_ENTRIES = 4096
_MAX_ACTIVE = 1024
_MAX_WITHDRAWN = 1024
_MAX_ENTRY_BYTES = 1048576
_MAX_ROW_MAP_BYTES = 16 * 1048576
_MAX_CORE_BYTES = 262144


class ComparisonError(ValueError):
    """Content-free refusal of the comparison checks."""

    __slots__ = ()


@dataclass(frozen=True, repr=False)
class _ExperimentSide:
    """One variant's admitted experiment declaration.

    The plan is the wire-admitted declared plan; the dataset, cohort,
    selected entries, selection label and queries are the same admitted
    data the single-run preflight consumed; the grade budget is the
    declared envelope.  Construction here confers no trust: the
    upstream admission (plan wire admission, dataset admission, cohort
    input admission) supplies it.
    """

    plan: object
    dataset: object
    cohort: object
    selected: tuple
    queries: tuple
    selection: str
    grade_budget: object


def _check(value):
    if not value:
        raise ValueError


def _digest(value):
    return hashlib.sha256(value).hexdigest()


def _entry(value):
    _check(type(value) is bytes and 0 < len(value) <= _MAX_ENTRY_BYTES)


def _pairs(pairs):
    obj = {}
    for key, value in pairs:
        _check(key not in obj)
        obj[key] = value
    return obj


def _reject(_):
    raise ValueError


def _decode_canonical(data, limit):
    """Bounded canonical-JSON projection of admitted declaration bytes.

    A format-neutral serialization discipline: ASCII, strict token
    admission, duplicate-key refusal and the exact canonical roundtrip.
    It validates no raw-only schema, kind or representation field.
    """
    _check(type(data) is bytes and 0 < len(data) <= limit)
    obj = json.loads(data.decode("ascii"), object_pairs_hook=_pairs,
                     parse_float=_reject, parse_constant=_reject)
    _check(json.dumps(obj, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False)
           .encode("ascii") == data)
    _check(type(obj) is dict)
    return obj


def _hex_list(value, low, high):
    _check(type(value) is list and low <= len(value) <= high)
    for item in value:
        _check(type(item) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", item) is not None)
    _check(value == sorted(set(value)))
    return tuple(value)


def _original_projection(catalog):
    """The exact canonical original-side projection of one loaded catalog.

    The carried bytes were re-derived against the actual original stores
    by the upstream verified catalog load; this projection only reads
    those structures, applies bounded structural checks to the admitted
    core and row-map bytes, and never re-opens a store or calls the
    raw-only format validators.  Nominal catalogs of either exact
    family carrier (the raw ``Catalog`` and the verified enriched
    ``EnrichedCatalog``) are accepted at this boundary: trust is
    supplied upstream by the owner admission, and the enriched
    carrier's additional membership field is not projected.
    """
    _check(type(catalog) in (raw_snapshot_catalog.Catalog, raw_snapshot_catalog.EnrichedCatalog))
    _check(type(catalog.revisions) is tuple and 1 <= len(catalog.revisions) <= _MAX_ENTRIES)
    _check(type(catalog.dependencies) is tuple and 1 <= len(catalog.dependencies) <= _MAX_ENTRIES)
    _check(type(catalog.blocks) is tuple and len(catalog.blocks) <= _MAX_ENTRIES)
    for value in (*catalog.revisions, *catalog.dependencies, *catalog.blocks):
        _entry(value)
    _check(type(catalog.rows) is tuple and 1 <= len(catalog.rows) <= _MAX_ROWS)
    for row in catalog.rows:
        _check(type(row) is raw_snapshot_catalog.CatalogRow)
        _entry(row.source_bytes)
        _entry(row.chunk_bytes)
    row_map = _decode_canonical(catalog.row_map_bytes, _MAX_ROW_MAP_BYTES)
    chunk_policy = row_map.get("chunk_policy_fingerprint")
    _check(type(chunk_policy) is str and re.fullmatch(r"[0-9a-f]{64}", chunk_policy) is not None)
    core = _decode_canonical(catalog.core_bytes, _MAX_CORE_BYTES)
    membership = core.get("sources")
    _check(type(membership) is dict
           and set(membership) == {"active_revisions", "withdrawn_revisions"})
    active = _hex_list(membership["active_revisions"], 1, _MAX_ACTIVE)
    withdrawn = _hex_list(membership["withdrawn_revisions"], 0, _MAX_WITHDRAWN)
    _check(not set(active) & set(withdrawn))
    revisions = tuple(sorted(catalog.revisions))
    dependencies = tuple(sorted(catalog.dependencies))
    blocks = tuple(sorted(catalog.blocks))
    sources = tuple(sorted(row.source_bytes for row in catalog.rows))
    counts = Counter(row.chunk_bytes for row in catalog.rows)
    chunks = tuple(sorted((data, count) for data, count in counts.items()))
    return (revisions, dependencies, blocks, sources, chunks, chunk_policy,
            active, withdrawn)


def _projection_id(projection):
    (revisions, dependencies, blocks, sources, chunks, chunk_policy,
     active, withdrawn) = projection
    return schema.fingerprint(dict(
        kind="contextual-comparison-source-identity-v1",
        revisions=[_digest(value) for value in revisions],
        dependencies=[_digest(value) for value in dependencies],
        blocks=[_digest(value) for value in blocks],
        sources=[_digest(value) for value in sources],
        chunks=[[_digest(data), count] for data, count in chunks],
        chunk_policy_fingerprint=chunk_policy,
        active_revisions=list(active),
        withdrawn_revisions=list(withdrawn),
    ))


def _common_source_identity(left, right):
    """The one fixed check over two verified catalogs.

    Each argument is one exact family carrier (the raw ``Catalog`` or
    the verified enriched ``EnrichedCatalog``); only the common
    admitted structures are read, never the variant-bound fields.
    Projects the common original-side fields of each catalog, compares
    the exact canonical projections and returns only the common content
    ID.  Refuses with the fixed content-free ``ComparisonError`` on any
    divergence of the verified revision/source/dependency and block
    bytes, the original chunk multiplicities, the fixed chunk policy or
    the relevant active/withdrawn membership.  Whole catalog equality is
    never used and no caller-declared identifier is compared: the
    variant representation, rendered text, vectors and terms may
    legitimately differ, and each artifact keeps its own selection
    generation and expected pin admission.
    """
    try:
        first = _original_projection(left)
        second = _original_projection(right)
        _check(first == second)
        return _projection_id(first)
    except Exception:
        raise ComparisonError(_MESSAGE) from None


def _cohort_binding(dataset, cohort):
    """Re-derive the ordered cohort binding against the admitted dataset.

    The selected cohort's case IDs must appear as the ordered subsequence
    of the admitted dataset's cases on the declared split; the walk
    returns the actual admitted case values in cohort order together
    with the preflight selection label re-derived from the same admitted
    data.
    """
    _check(type(cohort.split) is str and cohort.split in ("tuning", "held_out"))
    _check(type(cohort.case_ids) is tuple and 1 <= len(cohort.case_ids) <= 256)
    split_ids = []
    matched = []
    cursor = 0
    count = len(cohort.case_ids)
    for case in dataset.cases:
        if case.split == cohort.split:
            split_ids.append(case.case_id)
        if cursor < count and case.case_id == cohort.case_ids[cursor]:
            _check(case.split == cohort.split)
            matched.append(case)
            cursor += 1
    _check(cursor == count)
    if tuple(split_ids) == cohort.case_ids:
        return tuple(matched), "FULL_ADMITTED_SPLIT"
    return tuple(matched), "DECLARED_SUBSET"


def _experiment_projection(side):
    """The exact canonical common-experiment projection of one side.

    Reads only already admitted structures: the wire-admitted plan, the
    admitted dataset, the admitted cohort and selected entries and the
    declared queries.  It runs the existing evaluation-plan admission
    against the actual dataset and split, derives the producer query
    records through the existing producers, and projects the agreed
    common fields only: no raw question, payload, vector, trace or
    private payload is carried, and the variant-bound plan, snapshot,
    catalog, generation and query identifiers are never projected.
    Each selected record is bound to the exact admitted case value
    (not just its case ID), and the declared envelope fields are
    carried into the common identity.
    """
    from . import evaluation_program as program
    from . import provenance_records as provenance
    from . import source_cohort_runner as runner
    from . import text_evaluation_dataset as dataset_module

    _check(type(side) is _ExperimentSide)
    plan = side.plan
    _check(program._closed(plan, program.Plan))
    dataset = side.dataset
    _check(type(dataset) is dataset_module.Dataset)
    _check(type(dataset.cases) is tuple and 1 <= len(dataset.cases) <= 256)
    _check(dataset.case_count == len(dataset.cases))
    cohort = side.cohort
    _check(runner._closed(cohort, runner.Cohort))
    budget = side.grade_budget
    _check(program._closed(budget, program.GradeBudget))
    count = len(cohort.case_ids)
    _check(type(side.selected) is tuple and len(side.selected) == count)
    _check(type(side.queries) is tuple and len(side.queries) == count)
    _check(type(side.selection) is str)
    admitted_cases, selection = _cohort_binding(dataset, cohort)
    _check(side.selection == selection)
    for position, (entry, query) in enumerate(zip(side.selected, side.queries)):
        _check(type(entry) is tuple and len(entry) == 4)
        case, original, effective, restricted = entry
        _check(type(case) is dataset_module.Case)
        # Bind the selected record to the exact admitted case value,
        # not just its case ID.
        _check(case == admitted_cases[position])
        _check(type(original) is provenance.Grants)
        _check(type(effective) is provenance.Grants)
        _check(restricted is None or type(restricted) is provenance.Restrictions)
        _check(runner._closed(query, runner.Query))
        _check(query.case_id == case.case_id)
    # The existing finite bounds: the declared envelope drives the meter
    # and the existing cooperative deadline bounds the re-derivation.
    clock = runner._Deadline(time.monotonic(), _ADMISSION_DEADLINE_MS)
    meter = runner._Meter(budget.local_work, budget.local_payload, clock.check)
    program._plan_admission(plan, budget, dataset, side.selected, meter, clock)
    expected = program._expected_queries(
        plan, side.selected, side.queries, meter, clock)
    records = tuple(
        (
            record["case_id"],
            record["question_sha256"],
            record["payload_sha256"],
            record["original_authority_sha256"],
            record["effective_authority_sha256"],
            record["space_id"],
            record["definition_fingerprint"],
            record["policy_id"],
            record["execution_fingerprint"],
        )
        for record in map(program._plan_query_record, side.queries, expected)
    )
    return (
        dataset.dataset_id,
        dataset.split_id,
        cohort.split,
        cohort.case_ids,
        side.selection,
        tuple((field.name, getattr(budget, field.name))
              for field in fields(program.GradeBudget)),
        plan.protocol_id,
        plan.unknown_policy,
        plan.overlap_policy,
        plan.cutoffs,
        tuple((judgment.case_id, judgment.gold) for judgment in plan.judgments),
        records,
    )


def _experiment_identity(projection):
    (dataset_id, split_id, cohort_split, cohort_case_ids, selection,
     budget, protocol_id, unknown_policy, overlap_policy, cutoffs,
     judgments, queries) = projection
    return schema.fingerprint(dict(
        kind="contextual-comparison-experiment-identity-v1",
        dataset_id=dataset_id,
        split_id=split_id,
        cohort_split=cohort_split,
        cohort_case_ids=list(cohort_case_ids),
        selection=selection,
        grade_budget=dict(budget),
        protocol_id=protocol_id,
        unknown_policy=unknown_policy,
        overlap_policy=overlap_policy,
        cutoffs=list(cutoffs),
        judgments=[[case_id, [list(pair) for pair in gold]]
                   for case_id, gold in judgments],
        queries=[list(record) for record in queries],
    ))


def _common_experiment_identity(left, right):
    """The companion fixed check over two admitted variant declarations.

    Projects the common experiment fields of each side through the
    existing evaluation-plan admission and producer query records,
    compares the exact canonical projections and returns only the
    canonical domain-separated common-experiment identity.  Refuses with
    the fixed content-free ``ComparisonError`` on any divergence of the
    declared dataset and split, the ordered cohort, the selection, the
    fixed judgments, cutoffs or the existing protocol, unknown-grade and
    overlap policies, or of the common query and authority fields.  The
    variant-bound plan, snapshot, catalog, generation and query
    identifiers are never equated and no caller-declared identifier is
    compared.  Grants no eligibility, ranking, authorship, rights or
    current-read authority.  The boundary raises only after the
    routine-exception handler has left, so it retains no caught
    exception as context; the fixed content-free refusal carries no
    diagnostics.
    """
    refused = False
    projection = None
    try:
        projection = _experiment_projection(left)
        _check(projection == _experiment_projection(right))
    except Exception:
        refused = True
    if refused:
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain its caught exception as context;
        # from None keeps the suppression explicit.
        raise ComparisonError(_EXPERIMENT_MESSAGE) from None
    return _experiment_identity(projection)


# ---------------------------------------------------------------------------
# The normal private fixed comparison entry over the actual held raw and
# enriched owners and one opened resident CPU encoder (OAP
# PAR-011-MATCHED-EVALUATION-ENTRY-A).
#
# This entry is the normal composition over already admitted evidence.
# It borrows the independently held expected-generation raw and enriched
# owners, the actual stores and the exact opened resident CPU encoder,
# verifies both family catalog identities and the common closed original
# evidence before comparing, runs the fixed normal raw and retained
# enriched query paths across the same bounded admitted held-out case
# sequence, admits the fixed gold from canonical dataset bytes against the
# shared verified originals, grounds the judged and ranked original chunk
# IDs in both actual catalog projections, scores each side with the
# existing bounded rank metrics (preserving undefined values and ties) and
# binds the deterministic paired result to the common source and admitted
# experiment inputs.  A detached catalog, provided ranking or score supplies
# no authority; every missing, inconsistent or stale paired evidence is
# refused with the fixed content-free error before a report can leave.
#
_PAIR_MESSAGE = "comparison paired result refused"
_MAX_CUTOFFS = 16
_MAX_DATASET_BYTES = 16 * 1048576
_MAX_BUNDLES = 128


@dataclass(frozen=True, repr=False)
class _PairedComparisonResult:
    """Deterministic paired comparison result over two held families.

    Carries only the common identity, the admitted case and chunk
    identifiers, the bounded aggregate results and the honest markers;
    no raw question, payload, vector, trace or private payload is
    carried.  The raw and enriched family identifiers (snapshot,
    catalog, query) stay distinct per family and are never equated
    across variants; the only cross-family identities are the common
    source ID and the domain-separated paired result ID.  Carrying
    this confers no qualification, eligibility, ranking or read
    authority.
    """

    common_source_id: str
    raw_snapshot_id: str
    enriched_snapshot_id: str
    raw_catalog_id: str
    enriched_catalog_id: str
    dataset_id: str
    split_id: str
    dataset_sha256: str
    gold_binding_id: str
    cases: tuple
    query_execution_fingerprint: str
    policy_epoch: str
    raw_aggregate: object
    enriched_aggregate: object
    paired_result_id: str
    execution_origin: str = "SUPPLIED_UNVERIFIED"
    authorization_status: str = "SUPPLIED_POLICY_PROVIDER_ONLY"
    qualification: str = "NOT_QUALIFIED"


def _row_key(row):
    """The exact admitted (revision, extraction, chunk) row key."""
    declaration = json.loads(row.declaration_bytes)
    return (
        declaration["revision_id"],
        declaration["extraction_id"],
        declaration["chunk_id"],
    )


def _chunk_covers(row, span):
    """Whether the admitted original chunk of one row covers one gold span.

    The row's chunk bytes were re-derived against the actual original
    stores by the upstream verified catalog load; this only reads the
    admitted chunk structure and checks the source fragments against
    the declared span interval.
    """
    chunk = json.loads(row.chunk_bytes)
    if chunk["revision_id"] != span.revision_id or chunk["extraction_id"] != span.extraction_id:
        return False
    for fragment in chunk["fragments"]:
        if (
            fragment.get("kind") == "source"
            and fragment["block_id"] == span.block_id
            and fragment["start"] <= span.start
            and span.end <= fragment["end"]
        ):
            return True
    return False


def _requirement_grounding(rows_by_key, requirement):
    """Ground one declared requirement into one catalog's chunk IDs.

    Returns the set of chunk IDs of the rows of this catalog that cover
    every span of at least one of the declared alternatives.
    """
    grounded = set()
    for alternative in requirement.alternatives:
        candidates = None
        for span in alternative:
            covering = {
                key[2]
                for key, row in rows_by_key.items()
                if key[0] == span.revision_id
                and key[1] == span.extraction_id
                and _chunk_covers(row, span)
            }
            candidates = covering if candidates is None else candidates & covering
            if not candidates:
                break
        if candidates:
            grounded.update(candidates)
    return grounded


def _case_gold(case, raw_rows, enriched_rows):
    """The case gold over original chunk IDs grounded in both projections.

    Each declared requirement is grounded row-by-row into the chunk IDs
    of each actual catalog projection; a requirement counts as grounded
    in a chunk ID only when that ID exists in both projections and the
    chunk covers the requirement's declared alternatives.  The case
    gold carries, for each grounded chunk ID, the maximum declared
    grade among the requirements grounded in it, in ascending chunk ID
    order (the existing bounded rank metrics preserve undefined values
    and ties from this gold).  A case with no declared requirements
    stays undefined rather than refused; a case with declared
    requirements that ground in no chunk common to both projections
    is missing paired evidence and is refused.
    Every declared requirement must ground in at least one chunk ID
    common to both projections: a requirement that grounds nowhere is
    missing paired evidence and is refused rather than dropped from
    the scored denominator.
    The caller supplies the rows of each actual catalog whose admitted
    scope stays readable under the admitted case scope and the current
    restrictions, so a restricted alternative never enters the scored
    denominator.
    """
    common_keys = set(raw_rows) & set(enriched_rows)
    raw_common = {key: row for key, row in raw_rows.items() if key in common_keys}
    enriched_common = {key: row for key, row in enriched_rows.items() if key in common_keys}
    grounded = {}
    for requirement in case.requirements:
        both = _requirement_grounding(raw_common, requirement) & _requirement_grounding(
            enriched_common, requirement
        )
        _check(both)
        for chunk_id in both:
            grounded[chunk_id] = max(grounded.get(chunk_id, 0), requirement.grade)
    return tuple(sorted((chunk_id, grade) for chunk_id, grade in grounded.items()))


def _ranking_chunk_ids(hits):
    """The ranked original chunk IDs of one family's fused result.

    In rank order, one entry per distinct chunk at its first returned
    rank.
    """
    seen = set()
    ranking = []
    for hit in hits:
        _check(type(hit.chunk_id) is str and 0 < len(hit.chunk_id) <= 256)
        if hit.chunk_id not in seen:
            seen.add(hit.chunk_id)
            ranking.append(hit.chunk_id)
    return tuple(ranking)


def _authority_observation(value):
    """Bounded validation of one provider authority observation.

    Returns the current policy tuple: the epoch, the admitted grants
    and restrictions, the genuine unavailable partitions and the
    authority hash over the admitted grants.
    """
    from . import raw_lexical_search as lexical_module
    from . import raw_snapshot_query as query_module

    _check(type(value) is query_module.QueryAuthority)
    _check(type(value.epoch) is str and re.fullmatch(r"[0-9a-f]{64}", value.epoch) is not None)
    grants, restrictions = lexical_module._authority(value.grants, value.restrictions)
    _check(grants is not None)
    unavailable = value.unavailable_partitions
    _check(type(unavailable) is tuple and len(unavailable) <= 128)
    _check(
        all(
            type(item) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", item) is not None
            for item in unavailable
        )
    )
    _check(tuple(sorted(set(unavailable))) == unavailable)
    return (
        value.epoch,
        grants,
        restrictions,
        unavailable,
        lexical_module._authority_hash(grants, restrictions),
    )


def _case_scope_admission(grants, restrictions, case_scope, check):
    """Bind one case's declared source scope under the current authority.

    Runs the existing case-scope helper (the shared-binder authority
    admission of the exact admitted principal intersected with the
    genuine case declaration) and requires the declared source scope to
    stay fully readable under the current grants.
    """
    from . import source_bound_stage_loss as stage_loss_module

    meter = stage_loss_module._Meter()
    meter.check = check
    _original, effective, _restricted = stage_loss_module._admit_authority(
        grants, restrictions, case_scope, meter, check
    )
    _check(
        set(effective.corpora) == set(case_scope.corpora)
        and set(effective.versions) == set(case_scope.versions)
        and set(effective.labels) == set(case_scope.labels)
    )
    return effective


def _resolve_hits(hits, rows_by_key, common_keys):
    """Resolve each actual hit against one family's admitted row evidence.

    Every hit's original citation is the exact chunk, scope and
    representation of the row its (revision, extraction, chunk) key
    admits in this family's loaded catalog, and the key must exist in
    the common row correspondence of the two actual catalogs.
    """
    for hit in hits:
        _check(type(hit.chunk_id) is str and 0 < len(hit.chunk_id) <= 256)
        matches = [
            (key, row)
            for key, row in rows_by_key.items()
            if key[0] == hit.revision_id and key[2] == hit.chunk_id
        ]
        _check(len(matches) == 1)
        key, row = matches[0]
        _check(key in common_keys)
        _check(
            row.chunk_bytes == hit.original_chunk_bytes
            and row.scope_bytes == hit.scope_bytes
            and row.representation_id == hit.representation_id
        )


def _paired_result_identity(
    common_source_id,
    raw_snapshot_id,
    enriched_snapshot_id,
    raw_catalog_id,
    enriched_catalog_id,
    dataset,
    gold,
    cases,
    query_execution_fingerprint,
    policy_epoch,
    caps,
    cutoffs,
    raw_aggregate,
    enriched_aggregate,
):
    """The domain-separated deterministic paired result identity.

    Binds the result to the common source ID and the admitted
    experiment inputs: the dataset and split, the gold binding, the
    held-out case sequence with its per-case gold, per-case actual
    query payload digest, per-case admitted effective scope digest and
    per-side ranked original chunk IDs, the common encoder declaration
    and current policy epoch declared across the cohort, the caps and
    cutoffs and the two bounded aggregate fingerprints.  No raw
    question, payload, vector, trace or private payload is carried.
    """
    return schema.fingerprint(
        dict(
            kind="contextual-comparison-paired-result-v1",
            common_source_id=common_source_id,
            raw_snapshot_id=raw_snapshot_id,
            enriched_snapshot_id=enriched_snapshot_id,
            raw_catalog_id=raw_catalog_id,
            enriched_catalog_id=enriched_catalog_id,
            dataset_id=dataset.dataset_id,
            split_id=dataset.split_id,
            dataset_sha256=hashlib.sha256(dataset.canonical_bytes).hexdigest(),
            gold_binding_id=gold.binding_id,
            cases=[
                [
                    case_id,
                    [[ident, grade] for ident, grade in case_gold],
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
                ) in cases
            ],
            query_execution_fingerprint=query_execution_fingerprint,
            policy_epoch=policy_epoch,
            caps=list(caps),
            cutoffs=list(cutoffs),
            raw_aggregate_fingerprint=raw_aggregate.input_fingerprint,
            enriched_aggregate_fingerprint=enriched_aggregate.input_fingerprint,
        )
    )


def _pinned_pair_comparison(
    originals,
    derived,
    raw_root,
    raw_owner,
    enriched_root,
    enriched_owner,
    encoder,
    dataset_bytes,
    bundle_ids,
    authorization_provider,
    *,
    dense_k=60,
    lexical_k=60,
    partition_cap=60,
    k=60,
    cutoffs=(20, 60),
    deadline_ms=120000,
):
    """Normal private fixed comparison entry over the held paired families.

    Borrows the independently held expected-generation raw and enriched
    owners, the actual stores and the exact opened resident CPU encoder.
    Before any query it verifies both family catalog identities and the
    common closed original evidence (the existing checked source
    identity over the loaded catalogs, plus the explicit row-by-row
    binding of the current authorized original row scope across the two
    actual catalogs, which the legacy projection does not cover).  It
    admits the fixed gold from canonical dataset bytes revalidated
    against the shared verified originals, then runs the fixed normal
    raw and retained enriched query paths across the same bounded
    admitted held-out case sequence.  Before a case's queries dispatch,
    every declared gold requirement must have an exact common
    grounding readable in the admitted case scope and the current
    restrictions.  The entry requires the actual query payload
    digests, encoder declaration, query text, effective scope, caps
    and current policy to match across both paths while each family
    keeps its distinct snapshot and catalog identity, and each
    family's actual hybrid query identity is the fixed ranker
    identity of its own query domain over the expected catalog, the
    admitted encoder declaration, the actual per-case payload and
    authority and the common experiment settings, never equated
    across families.  It grounds the judged and ranked original
    chunk IDs in both actual catalog projections, scores each side
    with the existing bounded rank metrics (preserving undefined
    values and ties), observes the final reported result at the fixed
    last effect boundary immediately before release and binds the
    deterministic paired result to the common source and admitted
    experiment inputs.  A detached catalog, provided ranking or score
    supplies no authority; every missing, inconsistent or stale paired
    evidence is refused with the fixed content-free boundary before a
    report can leave.
    """
    try:
        return _pinned_pair(
            originals,
            derived,
            raw_root,
            raw_owner,
            enriched_root,
            enriched_owner,
            encoder,
            dataset_bytes,
            bundle_ids,
            authorization_provider,
            dense_k,
            lexical_k,
            partition_cap,
            k,
            cutoffs,
            deadline_ms,
        )
    except Exception:
        raise ComparisonError(_PAIR_MESSAGE) from None


def _pinned_pair(
    originals,
    derived,
    raw_root,
    raw_owner,
    enriched_root,
    enriched_owner,
    encoder,
    dataset_bytes,
    bundle_ids,
    provider,
    dense_k,
    lexical_k,
    partition_cap,
    k,
    cutoffs,
    deadline_ms,
):
    from . import derived_store as derived_store_module
    from . import query_embedding as encoder_module
    from . import raw_hybrid_search as hybrid_module
    from . import raw_lexical_search as lexical_module
    from . import provenance_records as records_module
    from . import raw_snapshot_pin as pin_module
    from . import raw_snapshot_publication as publication_module
    from . import raw_snapshot_query as query_module
    from . import raw_snapshot_selection as selection_module
    from . import supplied_rank_metrics as metrics_module
    from . import text_evaluation_dataset as dataset_module
    from . import text_evaluation_gold_binding as gold_module
    from .source_admission import OriginalStore

    # The fixed content-free boundary: both actual held family owners
    # over the exact stores and configured roots, the exact opened
    # resident encoder and the bounded evaluation inputs.  Nothing
    # supplied here provides a parser, ranker, authority or owner.
    _check(type(originals) is OriginalStore and type(derived) is derived_store_module.Store)
    publication_module._path_check(raw_root)
    publication_module._path_check(enriched_root)
    _check(len(raw_root[1:].split("/")) <= 64 and len(enriched_root[1:].split("/")) <= 64)
    _check(raw_root != enriched_root)
    _check(
        type(raw_owner) is pin_module.PinOwner
        and raw_owner.state == "ACTIVE"
        and raw_owner.op.kind == selection_module._KIND
        and raw_owner.op.path == raw_root
        and raw_owner.originals is originals
        and raw_owner.derived is derived
    )
    _check(
        type(enriched_owner) is pin_module.PinOwner
        and enriched_owner is not raw_owner
        and enriched_owner.state == "ACTIVE"
        and enriched_owner.op.kind == selection_module._ENRICHED_KIND
        and enriched_owner.op.path == enriched_root
        and enriched_owner.originals is originals
        and enriched_owner.derived is derived
    )
    _check(type(encoder) is encoder_module.ResidentQueryEncoder and encoder._state == "open")
    _check(callable(provider))
    _check(all(type(v) is int and 1 <= v <= 60 for v in (dense_k, lexical_k, partition_cap, k)))
    _check(
        type(cutoffs) is tuple
        and 1 <= len(cutoffs) <= _MAX_CUTOFFS
        and all(type(v) is int and 1 <= v <= 4096 for v in cutoffs)
        and all(a < b for a, b in zip(cutoffs, cutoffs[1:]))
    )
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    _check(type(dataset_bytes) is bytes and 0 < len(dataset_bytes) <= _MAX_DATASET_BYTES)
    _check(type(bundle_ids) is tuple and 0 <= len(bundle_ids) <= _MAX_BUNDLES)
    for ident in bundle_ids:
        _check(type(ident) is str and re.fullmatch(r"[0-9a-f]{64}", ident) is not None)
    _check(all(a < b for a, b in zip(bundle_ids, bundle_ids[1:])))

    end = time.monotonic() + deadline_ms / 1000

    def remaining():
        ms = math.floor((end - time.monotonic()) * 1000)
        _check(ms > 0)
        return ms

    # One observing wrapper around the current reader policy provider:
    # the fixed query paths call it at their effect boundaries and the
    # entry compares its observations across both paths and the final
    # reported result.  The underlying provider is called unchanged.
    observations = []

    def observing(boundary, admission):
        value = provider(boundary, admission)
        observations.append((boundary, value))
        return value

    # Both held targets freshly revalidate against the exact pointer
    # identities and the two family catalogs materialize through the
    # fixed family loaders before anything is compared.
    raw_held = raw_owner.check(deadline_ms=remaining())
    _check(type(raw_held) is pin_module.PinData)
    raw_pointer, raw_data = raw_held.pointer, raw_held.data
    enriched_held = enriched_owner.check(deadline_ms=remaining())
    _check(type(enriched_held) is pin_module.PinData)
    enriched_pointer, enriched_data = enriched_held.pointer, enriched_held.data
    _check(
        raw_pointer.snapshot_id == raw_data.snapshot_id
        and hashlib.sha256(raw_data.core_bytes).hexdigest() == raw_pointer.core_sha256
        and enriched_pointer.snapshot_id == enriched_data.snapshot_id
        and hashlib.sha256(enriched_data.core_bytes).hexdigest() == enriched_pointer.core_sha256
    )
    _check(raw_pointer.snapshot_id != enriched_pointer.snapshot_id)
    remaining()
    raw_catalog = raw_snapshot_catalog.load_catalog(
        originals, derived, raw_root, raw_pointer.snapshot_id, deadline_ms=remaining()
    )
    enriched_catalog = raw_snapshot_catalog.load_retained_enriched_catalog(
        enriched_owner, originals, derived, enriched_root, deadline_ms=remaining()
    )
    _check(raw_catalog.catalog_id != enriched_catalog.catalog_id)
    # The common closed original evidence: the existing checked source
    # identity over the two loaded catalogs.
    common_source_id = _common_source_identity(raw_catalog, enriched_catalog)
    # The legacy projection does not cover the admitted original row
    # scope: bind the current authorized original row scope across the
    # two actual catalogs row by row before comparing.
    raw_rows = {}
    enriched_rows = {}
    for row in raw_catalog.rows:
        key = _row_key(row)
        _check(key not in raw_rows)
        raw_rows[key] = row
    for row in enriched_catalog.rows:
        key = _row_key(row)
        _check(key not in enriched_rows)
        enriched_rows[key] = row
    _check(set(raw_rows) == set(enriched_rows))
    for key in raw_rows:
        _check(raw_rows[key].scope_bytes == enriched_rows[key].scope_bytes)
    remaining()

    # The fixed gold from canonical dataset bytes, revalidated against
    # the shared verified originals.
    dataset = dataset_module.admit(dataset_bytes, deadline_ms=min(remaining(), 30000))
    held_out = tuple(case for case in dataset.cases if case.split == "held_out")
    _check(1 <= len(held_out))
    gold = gold_module.bind(
        originals, derived, dataset_bytes, bundle_ids, deadline_ms=min(remaining(), 120000)
    )
    remaining()

    # The family admitted encoder declarations from the verified held
    # snapshot cores: the space, definition, policy and execution the
    # actual hybrid query identity of each family must carry.
    raw_embedding = json.loads(raw_data.core_bytes)["embedding"]
    enriched_embedding = json.loads(enriched_data.core_bytes)["embedding"]

    def now():
        _check(time.monotonic() < end)

    common_keys = set(raw_rows)
    common_chunk_ids = {key[2] for key in common_keys}

    # The fixed normal raw and retained enriched query paths across the
    # same bounded admitted held-out case sequence, under the shared
    # resident encoder and the current reader policy declared across
    # the cohort.  Each case's paired payload and ranking identities
    # match only the corresponding evidence of that case and are bound
    # per case in the reported identity.
    cases = []
    execution = epoch = None
    first_outer_policy = None
    last_admission = None
    for case in held_out:
        question_sha = hashlib.sha256(case.question.encode("utf-8")).hexdigest()
        case_admission = query_module.QueryAdmission(
            raw_pointer.snapshot_id, raw_pointer.core_sha256, question_sha
        )
        # The fixed current provider supplies the full current
        # authority for the case before either query path runs.
        case_observation = _authority_observation(observing("before_case", case_admission))
        outer_policy = (case_observation[0], case_observation[3], case_observation[4])
        if first_outer_policy is None:
            first_outer_policy = outer_policy
        else:
            _check(outer_policy == first_outer_policy)
        # The admitted effective case scope: the existing case-scope
        # helper intersects the current grants with the case's declared
        # source scope, which must stay fully readable.
        case_scope = _case_scope_admission(
            case_observation[1], case_observation[2], case.scope, now
        )
        expected_scope_grants, expected_scope_restrictions = lexical_module._authority(
            case_scope, case_observation[2]
        )
        case_authority_sha = lexical_module._authority_hash(
            expected_scope_grants, expected_scope_restrictions
        )

        # The declared gold must be readable in both projections
        # before dispatch: the case gold is computed once over the
        # rows whose admitted scope stays readable under the admitted
        # case scope and the current restrictions, and every declared
        # requirement must ground in that exact filtered tuple, which
        # is carried unchanged into the scored result.  A case with
        # no declared requirements stays undefined.
        readable = {
            key: row
            for key, row in raw_rows.items()
            if records_module.reader_allows(
                records_module.admit_record("Scope", row.scope_bytes),
                case_scope,
                case_observation[2],
            )
        }
        readable_enriched = {
            key: row
            for key, row in enriched_rows.items()
            if records_module.reader_allows(
                records_module.admit_record("Scope", row.scope_bytes),
                case_scope,
                case_observation[2],
            )
        }
        case_gold = _case_gold(case, readable, readable_enriched)

        # The effective case scope is carried into both real queries:
        # the case provider observes the fresh current authority on the
        # original provider at every real query boundary, compares that
        # observation with the original outer policy, and returns the
        # fresh bounded intersection with the admitted case scope, so
        # an outer grant that also permits another partition cannot
        # broaden the case's declared retrieval scope.

        def case_provider(boundary, admission):
            fresh = observing(boundary, admission)
            fresh_observation = _authority_observation(fresh)
            _check(
                (fresh_observation[0], fresh_observation[3], fresh_observation[4])
                == outer_policy
            )
            fresh_scope = _case_scope_admission(
                fresh_observation[1], fresh_observation[2], case.scope, now
            )
            return query_module.QueryAuthority(
                fresh_observation[0], fresh_scope, fresh_observation[2], fresh_observation[3]
            )

        raw_start = len(observations)
        raw_result = query_module.search_pinned_data(
            originals,
            derived,
            raw_root,
            raw_owner,
            encoder,
            case.question,
            case_provider,
            dense_k=dense_k,
            lexical_k=lexical_k,
            partition_cap=partition_cap,
            k=k,
            deadline_ms=remaining(),
        )
        enriched_start = len(observations)
        enriched_result = query_module.search_retained_enriched_data(
            originals,
            derived,
            enriched_root,
            enriched_owner,
            encoder,
            case.question,
            case_provider,
            dense_k=dense_k,
            lexical_k=lexical_k,
            partition_cap=partition_cap,
            k=k,
            deadline_ms=remaining(),
        )
        case_end = len(observations)
        # The fixed call graph: the raw path observes its three effect
        # boundaries once; the retained enriched path observes its
        # before_encode twice, the second after its full held-catalog
        # revalidation.  Every real boundary observes the original
        # provider's fresh current authority, which compares exactly
        # with the case's outer policy.
        _check(
            [boundary for boundary, _ in observations[raw_start:enriched_start]]
            == ["before_encode", "before_retrieval", "before_return"]
            and [boundary for boundary, _ in observations[enriched_start:case_end]]
            == ["before_encode", "before_encode", "before_retrieval", "before_return"]
        )
        for _boundary, value in observations[raw_start:case_end]:
            _check(_authority_observation(value) == case_observation)
        # The matching actual query identity for this case across both
        # paths, bound to the case's own question and admitted scope...
        _check(
            raw_result.question_sha256 == enriched_result.question_sha256 == question_sha
            and raw_result.query_payload_sha256 == enriched_result.query_payload_sha256
            and raw_result.query_execution_fingerprint
            == enriched_result.query_execution_fingerprint
            and raw_result.authority_sha256 == enriched_result.authority_sha256
            == case_authority_sha
            and raw_result.policy_epoch == enriched_result.policy_epoch
        )
        # ...and the common encoder declaration and current policy
        # declared across the cohort.
        if execution is None:
            execution = raw_result.query_execution_fingerprint
            epoch = raw_result.policy_epoch
        else:
            _check(
                execution == raw_result.query_execution_fingerprint
                and epoch == raw_result.policy_epoch
            )
        _check(epoch == outer_policy[0])
        # Each family keeps its distinct snapshot, catalog and query
        # identity, with the returned ranker identity the just-loaded
        # catalog identity of that family.
        _check(
            raw_result.snapshot_id == raw_pointer.snapshot_id
            and enriched_result.snapshot_id == enriched_pointer.snapshot_id
            and raw_result.snapshot_id != enriched_result.snapshot_id
            and raw_result.hybrid.catalog_id == raw_catalog.catalog_id
            and enriched_result.hybrid.catalog_id == enriched_catalog.catalog_id
            and raw_result.hybrid.catalog_id != enriched_result.hybrid.catalog_id
            and raw_result.hybrid.snapshot_id == raw_result.snapshot_id
            and enriched_result.hybrid.snapshot_id == enriched_result.snapshot_id
        )
        # The actual hybrid query identity of each family is the fixed
        # ranker identity of its own query domain over the expected
        # catalog, the admitted encoder space, definition, policy and
        # execution, the actual per-case payload and authority and the
        # common experiment settings; the two family identities are
        # consumed separately and never equated.
        raw_query_identity = hybrid_module._sha(
            hybrid_module._wire(
                dict(
                    kind="raw-hybrid-query/v1",
                    snapshot_id=raw_pointer.snapshot_id,
                    catalog_id=raw_catalog.catalog_id,
                    query_text_sha256=question_sha,
                    query_payload_sha256=raw_result.query_payload_sha256,
                    query_space_id=raw_embedding["space_id"],
                    query_definition_fingerprint=raw_embedding["definition_fingerprint"],
                    query_policy_id=raw_embedding["query_policy_fingerprint"],
                    query_execution_fingerprint=raw_embedding[
                        "query_execution_fingerprint"
                    ],
                    authority_sha256=raw_result.authority_sha256,
                    dense_k=dense_k,
                    lexical_k=lexical_k,
                    partition_cap=partition_cap,
                    k=k,
                )
            )
        )
        enriched_query_identity = hybrid_module._sha(
            hybrid_module._wire(
                dict(
                    kind="enriched-hybrid-query/v1",
                    snapshot_id=enriched_pointer.snapshot_id,
                    catalog_id=enriched_catalog.catalog_id,
                    query_text_sha256=question_sha,
                    query_payload_sha256=enriched_result.query_payload_sha256,
                    query_space_id=enriched_embedding["space_id"],
                    query_definition_fingerprint=enriched_embedding[
                        "definition_fingerprint"
                    ],
                    query_policy_id=enriched_embedding["query_policy_fingerprint"],
                    query_execution_fingerprint=enriched_embedding[
                        "query_execution_fingerprint"
                    ],
                    authority_sha256=enriched_result.authority_sha256,
                    dense_k=dense_k,
                    lexical_k=lexical_k,
                    partition_cap=partition_cap,
                    k=k,
                )
            )
        )
        _check(
            raw_result.hybrid.query_id == raw_query_identity
            and enriched_result.hybrid.query_id == enriched_query_identity
            and raw_query_identity != enriched_query_identity
        )
        # Every actual hit resolves against its own admitted family's
        # original evidence and the common row correspondence; the
        # legitimate top-k candidate sets may differ per family and may
        # be empty.
        _resolve_hits(raw_result.hybrid.fusion.hits, raw_rows, common_keys)
        _resolve_hits(enriched_result.hybrid.fusion.hits, enriched_rows, common_keys)
        # The ranked original chunk IDs are grounded in both actual
        # catalog projections, independently of the other family's
        # candidate set.
        raw_ranking = _ranking_chunk_ids(raw_result.hybrid.fusion.hits)
        enriched_ranking = _ranking_chunk_ids(enriched_result.hybrid.fusion.hits)
        _check(set(raw_ranking) <= common_chunk_ids)
        _check(set(enriched_ranking) <= common_chunk_ids)
        cases.append(
            (
                case.case_id,
                case_gold,
                raw_result.query_payload_sha256,
                raw_result.authority_sha256,
                raw_ranking,
                enriched_ranking,
            )
        )
        last_admission = case_admission
        remaining()

    # Each side scores its own fixed ranking over the common case gold
    # with the existing bounded rank metrics; undefined values and ties
    # are preserved by the metrics.
    raw_cases = tuple(
        (case_id, case_gold, raw_ranking)
        for case_id, case_gold, _payload, _authority, raw_ranking, _enriched in cases
    )
    enriched_cases = tuple(
        (case_id, case_gold, enriched_ranking)
        for case_id, case_gold, _payload, _authority, _raw, enriched_ranking in cases
    )
    raw_aggregate = metrics_module.aggregate(
        raw_cases, cutoffs=cutoffs, deadline_ms=min(remaining(), 5000)
    )
    enriched_aggregate = metrics_module.aggregate(
        enriched_cases, cutoffs=cutoffs, deadline_ms=min(remaining(), 5000)
    )
    remaining()

    caps = (dense_k, lexical_k, partition_cap, k)
    paired_result_id = _paired_result_identity(
        common_source_id,
        raw_pointer.snapshot_id,
        enriched_pointer.snapshot_id,
        raw_catalog.catalog_id,
        enriched_catalog.catalog_id,
        dataset,
        gold,
        cases,
        execution,
        epoch,
        caps,
        cutoffs,
        raw_aggregate,
        enriched_aggregate,
    )
    # The final reported result is observed at the fixed last effect
    # boundary, after aggregate scoring and paired identity
    # construction and immediately before release: the fresh
    # observation of the original provider compares exactly with the
    # outer policy under which the cohort was served, and the admitted
    # per-case scopes are already bound into the reported cases.
    final_value = observing("before_report", last_admission)
    final_observation = _authority_observation(final_value)
    _check(
        (final_observation[0], final_observation[3], final_observation[4]) == first_outer_policy
    )
    remaining()
    return _PairedComparisonResult(
        common_source_id,
        raw_pointer.snapshot_id,
        enriched_pointer.snapshot_id,
        raw_catalog.catalog_id,
        enriched_catalog.catalog_id,
        dataset.dataset_id,
        dataset.split_id,
        hashlib.sha256(dataset.canonical_bytes).hexdigest(),
        gold.binding_id,
        tuple(cases),
        execution,
        epoch,
        raw_aggregate,
        enriched_aggregate,
        paired_result_id,
    )
