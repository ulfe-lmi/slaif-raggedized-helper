"""Fresh owner-bound enriched dual-projection partition (private internal seam).

Freshly binds one admitted enriched partition to its actual stored rows
and live authorized offline owner evidence, feeds the same exact subset
and positionally verified rows to the dense and lexical projections and
returns both payloads for the later manifest-aware admission.

The entry first freshly selects the exact private enriched wire subset
(``raw_snapshot_rows._enriched_subset``) for the declared partition: the
bounded enriched row-map kind gate, the ordered Row declarations with
expected ordinals, the exact canonical subset bytes and their digest.
It then requires bounded typed owner declarations
(``OwnerDeclaration``: the selected target's chunk ID plus the existing
authoritatively resolved journal root, plan bytes and builder) covering
those exact selected targets as a bijection.  The wire itself carries
no path: the chunk ID only identifies the selected target, while the
trusted internal owner declaration does carry the already resolved
journal root as an owner input, never derived from the wire.  The
current reader scope, annotation policy declaration, space and
definition expectations are the shared caller declarations.

Each selected row is bound with the actual stored-row owner binding
(``enriched_snapshot_source_rows.load_owned_enriched_row``) against the
admitted original bundle and the exact positional batch data: the
revalidated original target, revision, extraction, original metadata
and chunk policy on the internal expected row, the live accepted owner
reopened through the count-free read-side adapter, the exact stored
batch with the declared vector position revalidated, and the caller
expected space/definition bound against the stored dependencies.  From
the actual evidence the entry checks the common partition identity
(each bound row's exact authorized scope rechecks the
corpus/version/labels partition key against the wire partition, while
each row keeps its exact scope and citation bytes, since the scope
carries the document, revision and rights and may differ within one
partition), the definition fingerprint, the normalization policy, the
pinned enriched representation policy identity and the chunk policy
(the stored chunk policy on every bound row), retaining bounded
aggregate work, vector bytes, rendered text and total time.

The verified rows and the exact wire identity feed both projections:
the dense vectors remain paired with their exact ordered row
declarations (``raw_snapshot_dense._enriched_partition`` re-parses the
same exact map bytes and positionally rechecks every declaration), and
the lexical inputs come from the same bound render evidence
(``raw_snapshot_lexical._enriched_payload`` rechecks the subset bytes
against the admitted digest and the ordered row and rendered digest
correspondence).  The two payloads are cross-checked to agree on the
subset digest, partition, row declarations and encoder space.  The
original citation evidence (canonical chunk, source and scope bytes)
stays available through the existing common bound row view.  There is
no second source text or vector authority, no synthetic fallback, no
permissive mixed variant and no caller-supplied prepared payload: the
entry accepts no rendered text, vector, accepted record or payload
bytes as input, and a reversed stored position, a replaced owner or an
altered subset refuses content-free before either payload can be
admitted.

No manifest, catalog, publisher, normal CLI, persisted owner map, model
or hardware is added: the result is an in-memory staged value for the
later manifest-aware admission, and the runtime readers need the
separately scoped existing-COMPLETE owner path.  The entry performs no
derived payload publication, invokes no tokenizer, session or model,
and issues no new annotation transport on genuine completed inputs; the
existing owner lifecycle applies and does not establish a read-only
catalog.  The fixed verified entry
(``load_verified_enriched_partition``) shares the exact same subset
admission, source and scope verification, stored positional vectors,
count-free verified render and both projections through the journal's
fixed existing-COMPLETE route (the journal is never initialized or
modified), and returns the same staged value plus the bounded
per-row verified owner observations
(``enriched_retrieval.VerifiedOwnerEvidence``) in the wire row order,
so each observation is matched to the exact partition row's ordinal.
Entry selection is fixed in source: no public mode, detached accepted
value or wire-driven choice of lifecycle.  DHA NONE.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import re
import time
from pathlib import Path

from . import context_generation
from . import derived_store
from . import enriched_retrieval
from . import enriched_snapshot_source_rows
from . import ingestion_store
from . import provenance_records as p
from . import raw_snapshot_dense
from . import raw_snapshot_lexical
from . import raw_snapshot_rows
from . import raw_snapshot_source_rows
from . import retrieval_representation
from . import schema
from .source_admission import OriginalStore

_HEX = re.compile(r'[0-9a-f]{64}\Z')
_PLAN_BYTES = 131072
_MAP_BYTES = 16 * 1048576
_MAX_ROWS = 4096
_MAX_GROUPS = 128
_MAX_CHARS = 1000000
_MAX_RENDERED_BYTES = 8 * 1048576


class EnrichedPartitionsError(ValueError):
    """Content-free refusal of the owned enriched dual partition."""


@dataclass(frozen=True, slots=True)
class OwnerDeclaration:
    """Bounded typed owner input for one selected target.

    The declaration is a trusted internal owner input: the chunk ID
    identifies the selected wire target and the journal root is the
    already resolved owner path supplied by the caller.  The wire
    carries no path and none is derived from it.  The declaration
    confers no authority by itself: the live owner path inside the
    stored-row binding is the only annotation authority.
    """

    chunk_id: str
    journal_root: Path
    plan_bytes: bytes
    builder: context_generation.ParentRequestBuilder


@dataclass(frozen=True, slots=True)
class OwnedEnrichedPartition:
    """One freshly bound enriched partition staged for later admission.

    ``subset_bytes``/``subset_sha256`` are the exact private enriched
    wire subset; ``rows`` are the ordered wire declarations and
    ``bound_rows`` the existing common bound row views (original
    citation evidence and the single enriched rendered input each).
    ``dense`` is the encoded dense partition bound to the subset
    identity and ``lexical_bytes``/``lexical_sha256`` the
    variant-versioned private lexical payload.  This value is staged
    in memory only: it is not a persisted format and confers no
    authority to admit an enriched snapshot.
    """

    partition_id: str
    subset_sha256: str
    subset_bytes: bytes
    space_id: str
    definition_fingerprint: str
    rows: tuple[raw_snapshot_rows.Row, ...]
    bound_rows: tuple[raw_snapshot_source_rows.BoundRow, ...]
    dense: raw_snapshot_dense.DensePartition
    lexical_bytes: bytes
    lexical_sha256: str


@dataclass(frozen=True, slots=True)
class VerifiedEnrichedPartition:
    """One verified partition re-open through the fixed existing-COMPLETE route.

    The same staged fields as ``OwnedEnrichedPartition`` plus
    ``owner_evidence``: the bounded verified owner observations
    (``enriched_retrieval.VerifiedOwnerEvidence``; the verified job
    ID, the bare SHA-256 of the exact admitted plan bytes and the
    bare SHA-256 of the verified accepted member) in the wire row
    order, so each observation is matched to the exact partition
    row's ordinal.  The observations carry no path, builder or
    accepted object.  This value is staged in memory only: it is not
    a persisted format and confers no authority to admit an enriched
    snapshot or to resolve an owner path from the declarations.
    """

    partition_id: str
    subset_sha256: str
    subset_bytes: bytes
    space_id: str
    definition_fingerprint: str
    rows: tuple[raw_snapshot_rows.Row, ...]
    bound_rows: tuple[raw_snapshot_source_rows.BoundRow, ...]
    dense: raw_snapshot_dense.DensePartition
    lexical_bytes: bytes
    lexical_sha256: str
    owner_evidence: tuple[enriched_retrieval.VerifiedOwnerEvidence, ...]


def _check(condition):
    if not condition:
        raise ValueError


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _unprefixed_hex(value):
    return type(value) is str and _HEX.fullmatch(value) is not None


def _declared_digest(value):
    return (type(value) is str and len(value) == 71
            and value.startswith('sha256:') and _HEX.fullmatch(value[7:]) is not None)


def load_owned_enriched_partition(
    originals, derived, row_map_bytes, partition_id, *, owners,
    grants, restrictions, template_id, policy, space_id,
    definition_fingerprint, runtime=None, policy_observation=None,
):
    """Freshly bind one admitted enriched partition and stage both payloads.

    The exact private enriched wire subset is freshly selected for the
    declared partition; the bounded typed owner declarations must cover
    those exact selected targets as a bijection; every selected row is
    bound with the actual stored-row owner binding against the admitted
    original bundle and the exact positional batch data; the common
    partition identity, definition, normalization, representation and
    chunk policy are checked from the actual evidence (each bound
    row's exact authorized scope rechecks the corpus/version/labels
    partition key against the wire partition while each row keeps its
    exact scope and citation bytes); and the same verified rows and
    exact wire identity feed the dense and lexical projections, which
    must agree on the subset digest, partition, row declarations and
    encoder space.  The entry performs no derived payload
    publication, invokes no tokenizer, session or model, and issues no
    new annotation transport on genuine completed inputs.
    """
    try:
        return _load_enriched_partition(
            originals, derived, row_map_bytes, partition_id, owners,
            grants, restrictions, template_id, policy, space_id,
            definition_fingerprint, runtime, policy_observation,
            complete_only=False,
        )
    except Exception:
        raise EnrichedPartitionsError('enriched partition refused') from None


def load_verified_enriched_partition(
    originals, derived, row_map_bytes, partition_id, *, owners,
    grants, restrictions, template_id, policy, space_id,
    definition_fingerprint, runtime=None, policy_observation=None,
):
    """Re-open one verified enriched partition through the fixed route.

    The same bounded exact subset admission, original-backed source
    and scope verification, stored positional vectors, count-free
    verified render and both projections as the ordinary offline
    entry, with every selected row bound through the fixed verified
    stored-row route. A private slot scoped to this verified call can
    reuse parsing for adjacent rows of the same small structured bundle
    after a fresh container load, exact manifest and member byte checks,
    and fresh original revision, byte and scope checks. The journal's fixed
    existing-COMPLETE verification route is the only owner path, the
    journal directory and job record are never initialized or
    modified, and every state other than a verified COMPLETE refuses
    before any repair, append, annotation transport or output
    publication.  The result is the same staged partition value plus
    the bounded per-row verified owner observations in the wire row
    order (matched to each partition row's ordinal).  The entry
    performs no derived payload publication, invokes no tokenizer,
    session or model, and issues no new annotation transport on
    genuine verified inputs; the existing durable annotation journal
    and derived inventory stay byte-unchanged on every refusal.
    """
    try:
        return _load_enriched_partition(
            originals, derived, row_map_bytes, partition_id, owners,
            grants, restrictions, template_id, policy, space_id,
            definition_fingerprint, runtime, policy_observation,
            complete_only=True,
        )
    except Exception:
        raise EnrichedPartitionsError('enriched partition refused') from None


def _load_enriched_partition(
    originals, derived, row_map_bytes, partition_id, owners,
    grants, restrictions, template_id, policy, space_id,
    definition_fingerprint, runtime, policy_observation,
    complete_only,
):
    end = time.monotonic() + 30

    def check_time():
        _check(time.monotonic() < end)

    # Boundary shapes: content-free, before any store access.
    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    _check(type(row_map_bytes) is bytes and 0 < len(row_map_bytes) <= _MAP_BYTES)
    _check(_declared_digest(partition_id))
    _check(type(owners) is tuple and 1 <= len(owners) <= _MAX_ROWS)
    for declaration in owners:
        _check(type(declaration) is OwnerDeclaration)
        _check(_declared_digest(declaration.chunk_id))
        _check(type(declaration.journal_root) is type(Path()))
        _check(type(declaration.plan_bytes) is bytes
               and 1 <= len(declaration.plan_bytes) <= _PLAN_BYTES)
        _check(type(declaration.builder) is context_generation.ParentRequestBuilder)
    _check(type(grants) is p.Grants)
    _check(restrictions is None or type(restrictions) is p.Restrictions)
    _check(type(template_id) is str and 1 <= len(template_id) <= 128)
    _check(_declared_digest(policy))
    _check(_unprefixed_hex(space_id))
    _check(_declared_digest(definition_fingerprint))
    _check(runtime is None or _declared_digest(runtime))
    _check(policy_observation is None or callable(policy_observation))
    check_time()

    # 1. The exact private enriched wire subset, freshly selected: the
    #    bounded enriched kind gate, the ordered declarations and the
    #    exact canonical subset bytes with their digest.
    subset = raw_snapshot_rows._enriched_subset(row_map_bytes, partition_id)
    check_time()
    _check(len(subset.rows) >= 1)
    _check(len(subset.rows) * 1024 * 4 <= 16 * 1048576)
    groups = {(row.bundle_container_id, row.batch_container_id) for row in subset.rows}
    _check(len(groups) <= _MAX_GROUPS)

    # 2. The bounded typed owner declarations covering those exact
    #    selected targets as a bijection; no path is derived from the
    #    wire.  The wire header must match the caller declarations and
    #    the pinned enriched representation policy identity.
    _check(len(owners) == len(subset.rows))
    declared_chunks = [d.chunk_id for d in owners]
    _check(len(set(declared_chunks)) == len(declared_chunks))
    _check(set(declared_chunks) == {row.chunk_id for row in subset.rows})
    declarations = {d.chunk_id: d for d in owners}
    _check(subset.space_id == space_id)
    _check(subset.definition_fingerprint == definition_fingerprint)
    policy_hash = schema.fingerprint(dict(
        kind=enriched_snapshot_source_rows.ENRICHED_POLICY_KIND,
        enriched_policy=asdict(retrieval_representation.EnrichedPolicy()),
        batch_policy=asdict(retrieval_representation.BatchPolicy())))[7:]
    _check(subset.representation_policy_fingerprint == policy_hash)
    check_time()

    # 3. The actual stored-row owner binding for every selected row on
    #    the wire order, with the common partition identity,
    #    definition, normalization, representation and chunk policy
    #    checked from the actual evidence and bounded aggregate work,
    #    vector bytes, text and total time retained.  The lifecycle
    #    selection is fixed in source: the ordinary offline entry
    #    binds through the established owner lease and the fixed
    #    verified entry through the journal's fixed
    #    existing-COMPLETE route; no mode, detached accepted value or
    #    wire value chooses it.
    scratch = ingestion_store._AdjacentBundleParse() if complete_only else None
    if complete_only:
        loader = enriched_snapshot_source_rows._load_verified_partition_row
        options = {"scratch": scratch}
    else:
        loader = enriched_snapshot_source_rows.load_owned_enriched_row
        options = {}
    bound_rows = []
    pairs = []
    observations = []
    total_chars = total_bytes = 0
    try:
        for row in subset.rows:
            check_time()
            declaration = declarations[row.chunk_id]
            value = loader(
                originals, derived, row,
                journal_root=declaration.journal_root,
                plan_bytes=declaration.plan_bytes,
                builder=declaration.builder,
                grants=grants, restrictions=restrictions,
                template_id=template_id, policy=policy,
                space_id=space_id, definition_fingerprint=definition_fingerprint,
                runtime=runtime, policy_observation=policy_observation, **options,
            )
            check_time()
            # The verified entry carries exactly one bounded owner
            # observation per row (the verified job ID in the journal's
            # declared sha256-prefixed form and the bare SHA-256 of the
            # exact admitted plan bytes and of the verified accepted
            # member), matched to the wire row order; the ordinary
            # offline entry carries none.  The observation holds no
            # path, builder or accepted object.
            if complete_only:
                _check(type(value.owner_evidence) is
                       enriched_retrieval.VerifiedOwnerEvidence
                       and _declared_digest(value.owner_evidence.job_id)
                       and _unprefixed_hex(value.owner_evidence.plan_sha256)
                       and _unprefixed_hex(
                           value.owner_evidence.accepted_member_sha256))
                observations.append(value.owner_evidence)
            else:
                _check(value.owner_evidence is None)
            rendered = value.bound_row.rendered_text
            total_chars += len(rendered)
            total_bytes += len(rendered.encode('utf-8', 'strict'))
            _check(total_chars <= _MAX_CHARS and total_bytes <= _MAX_RENDERED_BYTES)
            _check(len(value.vector_bytes) == 1024 * 4)
            # Common partition identity from the actual evidence: the
            # bound row's exact authorized scope (which carries the
            # document, revision and rights and may differ within one
            # partition) rechecks the corpus/version/labels partition key
            # against the wire partition, while each row keeps its exact
            # scope and citation bytes.
            scope = json.loads(value.bound_row.scope_bytes)
            _check(schema.fingerprint(dict(
                schema=1, corpus=scope['corpus'], version=scope['version'],
                labels=scope['labels'])) == subset.partition_id)
            # Common normalization policy from the stored batch evidence.
            _check(value.normalization_policy_id == subset.normalization_policy_id)
            # Common chunk policy from the actual stored chunk evidence.
            chunk = json.loads(value.bound_row.chunk_bytes)
            _check(chunk['policy_id'] == 'sha256:' + subset.chunk_policy_fingerprint)
            # After validating each return, keep just the bound row view
            # and its positional BoundVectorRow (from the actual returned
            # bound declaration and its vector bytes); the stored batch
            # metadata stays transient and is not re-returned per row.
            bound_rows.append(value.bound_row)
            pairs.append(raw_snapshot_dense.BoundVectorRow(
                declaration=value.bound_row.declaration,
                vector_bytes=value.vector_bytes))
    finally:
        if scratch is not None:
            scratch.clear()
    check_time()

    # 4. The same verified rows and exact wire identity feed both
    #    projections: the dense vectors remain paired with their exact
    #    ordered row declarations (the dense recheck re-parses the same
    #    exact map bytes and matches every retained pair declaration
    #    against the parsed wire declaration) and the lexical inputs
    #    come from the same bound render evidence.
    dense = raw_snapshot_dense._enriched_partition(
        row_map_bytes, partition_id, tuple(pairs))
    check_time()
    header = dict(
        space_id=subset.space_id,
        definition_fingerprint=subset.definition_fingerprint,
        representation_policy_fingerprint=subset.representation_policy_fingerprint,
        chunk_policy_fingerprint=subset.chunk_policy_fingerprint,
        normalization_policy_id=subset.normalization_policy_id,
    )
    bound_rows = tuple(bound_rows)
    lexical = raw_snapshot_lexical._enriched_payload(
        header, subset.rows, subset.subset_bytes, subset.subset_sha256,
        bound_rows)
    check_time()

    # The two payloads agree on the subset digest, partition, row
    # declarations and encoder space.
    _check(dense.partition_id == subset.partition_id
           and dense.row_map_sha256 == subset.subset_sha256
           and dense.row_count == len(subset.rows)
           and dense.space_id == subset.space_id
           and dense.definition_fingerprint == subset.definition_fingerprint
           and dense.normalization_policy_id == subset.normalization_policy_id)
    record = raw_snapshot_lexical._record(lexical, raw_snapshot_lexical._ENRICHED_KIND)
    _check(record.partition_id == subset.partition_id
           and record.row_map_sha256 == subset.subset_sha256
           and record.space_id == subset.space_id
           and record.definition_fingerprint == subset.definition_fingerprint
           and record.representation_policy_fingerprint == subset.representation_policy_fingerprint
           and record.chunk_policy_fingerprint == subset.chunk_policy_fingerprint
           and record.normalization_policy_id == subset.normalization_policy_id
           and len(record.rows) == len(subset.rows))
    for wire, declared in zip(subset.rows, record.rows):
        _check(declared.ordinal == wire.ordinal
               and declared.partition_row == wire.partition_row
               and declared.chunk_id == wire.chunk_id
               and declared.representation_id == wire.representation_id
               and declared.rendered_sha256 == wire.rendered_sha256)
    check_time()
    if complete_only:
        return VerifiedEnrichedPartition(
            subset.partition_id,
            subset.subset_sha256,
            subset.subset_bytes,
            subset.space_id,
            subset.definition_fingerprint,
            subset.rows,
            bound_rows,
            dense,
            lexical,
            _digest(lexical),
            tuple(observations),
        )
    return OwnedEnrichedPartition(
        subset.partition_id,
        subset.subset_sha256,
        subset.subset_bytes,
        subset.space_id,
        subset.definition_fingerprint,
        subset.rows,
        bound_rows,
        dense,
        lexical,
        _digest(lexical),
    )
