"""Private fixed checks for the controlled raw-versus-enriched
comparison (OAP PAR-011-COMPARISON-SOURCE-BINDING-A and
PAR-011-COMPARISON-EXPERIMENT-A).

This module is under construction and does not expose a product
interface: it carries no ``__all__`` and two module-private checks.
``_common_source_identity`` is the fixed original-source check, which
the dependent paired comparison reuses by in-package import;
``_common_experiment_identity`` is its companion for the fixed
experiment declaration.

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
"""

import hashlib
import time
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
