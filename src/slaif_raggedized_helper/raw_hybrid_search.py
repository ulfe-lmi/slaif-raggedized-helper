"""Private source-backed hybrid DATA composition, without serving qualification."""
from dataclasses import asdict, dataclass
import hashlib
import importlib.metadata
import json
import math
import re
import time
import unicodedata

from . import derived_store, private_policy_pin_eligibility as pin_eligibility
from . import private_online_retained_scope as retained_scope
from . import raw_dense_search as dense, raw_lexical_search as lexical
from . import raw_rank_fusion as fusion, raw_snapshot_catalog as catalog
from . import provenance_records
from . import source_bound_stage_loss as stage_loss
from . import text_evaluation_dataset as evaluation_dataset
from .private_policy_request import PolicyRequestAdmission
from .raw_snapshot_pin import PinOwner
from .source_admission import OriginalStore


class HybridSearchError(ValueError):
    """Content-free refusal of the complete request."""


@dataclass(frozen=True, slots=True)
class HybridResult:
    snapshot_id: str
    catalog_id: str
    query_id: str
    query_text_sha256: str
    query_payload_sha256: str
    authority_sha256: str
    query_origin: str
    qualification: str
    dense: dense.DenseResult
    lexical: lexical.LexicalResult
    fusion: fusion.FusionResult


def _check(condition):
    if not condition:
        raise ValueError


def _wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'),
                      allow_nan=False).encode('utf-8')


def _sha(value):
    return hashlib.sha256(value).hexdigest()


def _ranking(modality, snapshot, catalog_id, query_id, hits):
    entries = tuple(fusion.Entry(h.ordinal, h.partition_id, h.chunk_id, h.revision_id,
                                 h.representation_id, h.rank) for h in hits)
    return fusion.Ranking(modality, 'COMPLETE', snapshot, catalog_id, query_id, entries)


def _trace_link(result, engine, expected, k, cap, remaining):
    """Admit bounded producer DTOs, then verify their old identity and linkage."""
    is_dense = engine is dense
    trace = result.trace
    trace_type = dense.DenseTrace if is_dense else lexical.LexicalTrace
    row_type = dense.DenseTraceRow if is_dense else lexical.LexicalTraceRow
    part_type = dense.DensePartitionTrace if is_dense else lexical.LexicalPartitionTrace
    _check(type(trace) is trace_type)

    def string(value, prefixed=False):
        _check(type(value) is str and len(value) <= 128)
        _check(re.fullmatch(('sha256:' if prefixed else '') + r'[0-9a-f]{64}', value))

    for name in ('trace_id', 'snapshot_id', 'catalog_id'):
        string(getattr(trace, name), True)
    for name, value in expected.items():
        actual = getattr(trace, name)
        _check(type(actual) is str and len(actual) <= 128)
        if name not in ('backend', 'method'):
            string(actual, name in ('snapshot_id', 'catalog_id', 'query_definition_fingerprint'))
        _check(actual == value)
    _check(type(trace.k) is int and trace.k == k and type(trace.partition_cap) is int
           and trace.partition_cap == cap)
    for name, value in (('input_origin', 'SUPPLIED_UNVERIFIED'),
                        ('qualification', 'NOT_QUALIFIED'),
                        ('authorization_status', 'SUPPLIED_SCOPE_CHECKS_ONLY'),
                        ('execution_status', 'NOT_ATTESTED')):
        actual = getattr(trace, name)
        _check(type(actual) is str and len(actual) <= 128 and actual == value)
    rows, parts = trace.rows, trace.partitions
    _check(type(rows) is tuple and len(rows) <= 4096 and type(parts) is tuple
           and len(parts) <= 128)
    sequences = [trace.selected_ordinals, trace.returned_ordinals]
    _check(type(sequences[0]) is tuple and len(sequences[0]) <= 4096
           and type(sequences[1]) is tuple and len(sequences[1]) <= k)
    total = sum(map(len, sequences))
    for part in parts:
        remaining()
        _check(type(part) is part_type)
        string(part.partition_id, True)
        for name in ('eligible_ordinals', 'ranked_ordinals', 'selected_ordinals',
                     'returned_ordinals'):
            seq = getattr(part, name)
            _check(type(seq) is tuple and len(seq) <= (k if name == 'returned_ordinals' else 4096))
            total += len(seq)
            _check(total <= 16504)
            sequences.append(seq)
    for row in rows:
        remaining()
        _check(type(row) is row_type and type(row.ordinal) is int and 0 <= row.ordinal < 4096)
        for name in ('partition_id', 'chunk_id', 'revision_id'):
            string(getattr(row, name), True)
        string(row.representation_id)
    for seq in sequences:
        remaining()
        for ordinal in seq:
            _check(type(ordinal) is int and 0 <= ordinal < 4096)
        remaining()
    counts = result.allowed_partition_counts if is_dense else result.partitions
    hit_type = dense.Hit if is_dense else lexical.Hit
    count_type = dense.PartitionCount if is_dense else lexical.PartitionCount
    _check(type(result.hits) is tuple and len(result.hits) <= k and
           type(counts) is tuple and len(counts) <= 128)
    count_names = ('eligible', 'selected', 'returned') if is_dense else (
        'eligible', 'matching', 'selected', 'returned')
    for count in counts:
        remaining()
        _check(type(count) is count_type)
        string(count.partition_id, True)
        for name in count_names:
            n = getattr(count, name)
            _check(type(n) is int and 0 <= n <= 4096)
    for name in count_names:
        n = getattr(result, name)
        _check(type(n) is int and 0 <= n <= 4096 and
               n == sum(getattr(count, name) for count in counts))
    _check(result.eligible == len(rows) and result.selected == len(trace.selected_ordinals)
           and result.returned == len(trace.returned_ordinals) == len(result.hits))
    before = result.eligible if is_dense else result.matching
    _check(type(result.partition_cap_applied) is bool and
           result.partition_cap_applied == (before > result.selected) and
           type(result.global_cap_applied) is bool and
           result.global_cap_applied == (result.selected > result.returned))
    remaining()
    if is_dense:
        engine._validate_trace(rows, parts, trace.selected_ordinals, trace.returned_ordinals,
                               counts, cap, k)
    else:
        engine._validate_trace(rows, parts, trace.selected_ordinals, trace.returned_ordinals,
                               counts, cap, k, remaining)
    remaining()
    by_ordinal = {row.ordinal: row for row in rows}
    for rank, hit in enumerate(result.hits, 1):
        remaining()
        _check(type(hit) is hit_type and type(hit.ordinal) is int and 0 <= hit.ordinal < 4096
               and type(hit.rank) is int and hit.rank == rank and type(hit.score) is float
               and math.isfinite(hit.score) and type(hit.scope_bytes) is bytes and
               type(hit.original_chunk_bytes if is_dense else hit.chunk_bytes) is bytes)
        for name in ('partition_id', 'chunk_id', 'revision_id'):
            string(getattr(hit, name), True)
        string(hit.representation_id)
        row = by_ordinal.get(hit.ordinal)
        _check(row is not None and all(getattr(hit, name) == getattr(row, name) for name in
               ('partition_id', 'chunk_id', 'revision_id', 'representation_id')))
    _check(tuple(hit.ordinal for hit in result.hits) == trace.returned_ordinals)
    header = {name: getattr(trace, name) for name in expected}
    obj = dict(schema=1, kind=('slaif-raw-dense-authorized-trace-v1' if is_dense else
                               'slaif-raw-lexical-authorized-trace-v1'),
               **header, k=k, partition_cap=cap, rows=[asdict(row) for row in rows],
               partitions=[asdict(part) for part in parts],
               selected_ordinals=trace.selected_ordinals, returned_ordinals=trace.returned_ordinals)
    remaining()
    _check(engine._trace_hash(obj, remaining) == trace.trace_id)
    remaining()


def search(originals, derived, store_root, snapshot_id, text, query_payload, *, query_space_id,
           query_definition_fingerprint, query_policy_id, query_execution_fingerprint, grants,
           restrictions=None, dense_k=60, lexical_k=60, partition_cap=60, k=60,
           deadline_ms=120000, trace=False):
    """Compose actual engines under one cooperative deadline and captured authority."""
    try:
        _check(type(trace) is bool)
        return _search(originals, derived, store_root, snapshot_id, text, query_payload,
                       query_space_id, query_definition_fingerprint, query_policy_id,
                       query_execution_fingerprint, grants, restrictions, dense_k, lexical_k,
                       partition_cap, k, deadline_ms, trace)
    except Exception:
        raise HybridSearchError('hybrid search refused') from None


def _search(originals, derived, root, snapshot, text, payload, space, definition, policy,
            execution, grants, restrictions, dense_k, lexical_k, cap, k, deadline_ms, trace,
            *, owner=None, admission=None, end=None, held=None):
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    end = time.monotonic() + deadline_ms / 1000 if end is None else end

    def remaining():
        ms = math.floor((end - time.monotonic()) * 1000)
        _check(ms > 0)
        return ms

    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    _check(type(root) is str and len(root) <= 4096 and root.startswith('/') and root != '/')
    _check(len(root.encode('utf-8')) <= 4096 and
           all(unicodedata.category(c) != 'Cc' for c in root) and
           all(part not in ('', '.', '..') for part in root[1:].split('/')))
    _check(type(snapshot) is str and re.fullmatch(r'sha256:[0-9a-f]{64}', snapshot))
    for value, prefix in ((space, ''), (definition, 'sha256:'), (policy, ''), (execution, '')):
        _check(type(value) is str and re.fullmatch(re.escape(prefix) + r'[0-9a-f]{64}', value))
    _check(all(type(value) is int and 1 <= value <= 60 for value in (dense_k, lexical_k, cap, k)))
    _check(type(text) is str and len(text) <= 8192)
    text_bytes = text.encode('utf-8')
    _check(len(text_bytes) <= 32768 and type(payload) is bytes and len(payload) == 4096)
    grants, restrictions = lexical._authority(grants, restrictions)
    _check(grants is not None)
    authority_pair = [grants.model_dump(mode='json'),
                      None if restrictions is None else restrictions.model_dump(mode='json')]
    authority_sha = _sha(_wire(authority_pair))
    remaining()
    for package, version in (('numpy', '2.5.4'), ('bm25s', '0.2.14'), ('scipy', '1.18.1')):
        _check(importlib.metadata.version(package) == version)
    import numpy as np
    import bm25s  # noqa: F401
    import scipy  # noqa: F401

    _check(np.__version__ == '2.5.4')
    query = np.frombuffer(payload, dtype='<f4')
    _check(bool(np.isfinite(query).all()) and abs(float(np.linalg.norm(query)) - 1) <= 1e-4)
    text_sha, payload_sha = _sha(text_bytes), _sha(payload)
    if owner is not None:
        # O2: the second genuine current observation, after verified
        # scope and actual association, after all earlier shared-body
        # validation and before the first real catalog call.
        pin_eligibility._genuine_recheck(admission, end)
        remaining()
    source = catalog.load_catalog(originals, derived, root, snapshot, deadline_ms=remaining())
    remaining()
    _check(type(source) is catalog.Catalog and source.snapshot_id == snapshot)
    analyzer_id = json.loads(source.core_bytes)['analyzer']['fingerprint']
    query_id = _sha(_wire(dict(kind='raw-hybrid-query/v1', snapshot_id=snapshot,
                               catalog_id=source.catalog_id, query_text_sha256=text_sha,
                               query_payload_sha256=payload_sha, query_space_id=space,
                               query_definition_fingerprint=definition, query_policy_id=policy,
                               query_execution_fingerprint=execution,
                               authority_sha256=authority_sha,
                               dense_k=dense_k, lexical_k=lexical_k, partition_cap=cap, k=k)))
    dr = dense.search(originals, derived, root, snapshot, payload, query_space_id=space,
                      query_definition_fingerprint=definition, query_policy_id=policy,
                      query_execution_fingerprint=execution, grants=grants,
                      restrictions=restrictions,
                      k=dense_k, partition_cap=cap, deadline_ms=remaining(), trace=trace)
    remaining()
    _check(type(dr) is dense.DenseResult and
           (dr.snapshot_id, dr.catalog_id, dr.query_payload_sha256, dr.query_origin,
            dr.qualification) == (snapshot, source.catalog_id, payload_sha,
                                  'SUPPLIED_UNVERIFIED', 'NOT_QUALIFIED'))
    if owner is not None:
        # O3: the third genuine current observation, after the real
        # dense output completes and before any real lexical call; a
        # detected change refuses here with zero new lexical and
        # fusion calls - an already-started earlier operation cannot
        # be undone.
        pin_eligibility._genuine_recheck(admission, end)
        remaining()
    lr = lexical.search(originals, derived, root, snapshot, text, grants=grants,
                        restrictions=restrictions, k=lexical_k, partition_cap=cap,
                        deadline_ms=remaining(), trace=trace)
    remaining()
    _check(type(lr) is lexical.LexicalResult and
           (lr.snapshot_id, lr.catalog_id, lr.query_text_sha256, lr.analyzer_fingerprint,
            lr.backend, lr.method) ==
           (snapshot, source.catalog_id, text_sha, analyzer_id,
            'bm25s-lucene/0.2.14/2.5.4/1.18.1', 'lucene'))
    if trace:
        common = dict(snapshot_id=snapshot, catalog_id=source.catalog_id,
                      authority_sha256=authority_sha)
        _trace_link(dr, dense, dict(**common, query_payload_sha256=payload_sha,
                    query_space_id=space, query_definition_fingerprint=definition,
                    query_policy_id=policy, query_execution_fingerprint=execution),
                    dense_k, cap, remaining)
        _trace_link(lr, lexical, dict(**common, query_text_sha256=text_sha,
                    analyzer_fingerprint=analyzer_id,
                    backend='bm25s-lucene/0.2.14/2.5.4/1.18.1', method='lucene'),
                    lexical_k, cap, remaining)
    else:
        _check(dr.trace is None and lr.trace is None)
    if owner is not None:
        # O4: the fourth genuine current observation, after the real
        # lexical response validation and optional trace links and
        # before the first real fusion call; a detected change refuses
        # here with zero new fusion, catalog or directory calls - an
        # already-started earlier operation cannot be undone.
        pin_eligibility._genuine_recheck(admission, end)
        remaining()
    fr = fusion.fuse(originals, derived, root, snapshot, query_id,
                     dense=_ranking('dense', snapshot, source.catalog_id, query_id, dr.hits),
                     lexical=_ranking('lexical', snapshot, source.catalog_id, query_id, lr.hits),
                     grants=grants, restrictions=restrictions, k=k, deadline_ms=remaining())
    remaining()
    _check(type(fr) is fusion.FusionResult and
           (fr.snapshot_id, fr.catalog_id, fr.query_id, fr.ranking_origin, fr.qualification,
            fr.dense_status, fr.lexical_status, fr.degraded) ==
           (snapshot, source.catalog_id, query_id, 'SUPPLIED_UNVERIFIED', 'NOT_QUALIFIED',
            'COMPLETE', 'COMPLETE', False))
    fresh = catalog.load_catalog(originals, derived, root, snapshot, deadline_ms=remaining())
    remaining()
    _check(fresh == source and fresh.catalog_id == source.catalog_id)
    if owner is not None:
        # Final owned validation under the single held guard: the
        # actual owner sequence with the association before and after
        # the one distinct last full reload, compared with the exact
        # originally held PinData bound before the body, not a newly
        # read alias.
        owner._association()
        loaded = owner._load(snapshot)
        owner._association()
        _check(loaded == held.data)
        remaining()
    result = HybridResult(snapshot, source.catalog_id, query_id, text_sha, payload_sha,
                          authority_sha, 'SUPPLIED_UNVERIFIED', 'NOT_QUALIFIED', dr, lr, fr)
    remaining()
    return result


def search_pinned(admission, owner, text, query_payload, *, query_space_id,
                  query_definition_fingerprint, query_policy_id,
                  query_execution_fingerprint, dense_k=60, lexical_k=60,
                  partition_cap=60, k=60, deadline_ms=30000, trace=False):
    """One fixed private held-pin route through the real hybrid search.

    Binds the exact admitted current selected-policy request
    (``private_policy_request.PolicyRequestAdmission``) and the exact
    active operator-owned pin (``raw_snapshot_pin.PinOwner``) to the
    existing hybrid engines: the stores, store root, snapshot identity
    and admitted grants come only from the actual owner and verified
    selected material; the principal's exact admitted scope is used
    with no additional caller restriction.  The caller supplies no
    root, stores, snapshot ID, grants, provider, callable, alternate
    clock or supplied_bytes.  One real nonblocking owner guard is held
    through the one existing hybrid body; the span never calls
    ``PinOwner.check`` or re-enters the borrowed preparation guard,
    and the private operation does not acquire, close or return
    ownership of the input pin.  One original absolute operation
    deadline, bounded to the accepted 1..30000 ms reader range, is
    clipped to the current request lifetime and anchors
    the owner operation's ``op.end`` only while held, restoring its
    original exact value in a finally before guard release on
    success, ordinary refusal and interruption.  Five genuine current
    observations run at the precisely named cuts: O1 after pure
    admission and nonblocking owner custody, with no association,
    catalog or source I/O; O2 after verified scope and actual
    association, before the first real catalog call in the shared
    body; O3 after real dense output completes, before any real
    lexical call, where a detected change refuses with zero new
    lexical and fusion calls; O4 after real lexical output completes
    and is validated, with its optional trace links, before the first
    real fusion call, where a detected change refuses with zero new
    fusion, catalog or directory calls; O5 after the final actual
    pin association/full revalidation and its post-load association,
    with the final exact authority check and the true remaining
    deadline, before usable return.  Scope drift, expired budget and
    late usable results refuse throughout.  The public :func:`search`
    signature, normal deadline and outcomes and every original caller
    path stay exact; this route exposes one fixed content-free
    ordinary refusal and preserves a non-Exception interruption
    object by identity.
    """
    try:
        _check(type(trace) is bool)
        return _search_pinned(admission, owner, text, query_payload, query_space_id,
                              query_definition_fingerprint, query_policy_id,
                              query_execution_fingerprint, dense_k, lexical_k,
                              partition_cap, k, deadline_ms, trace)
    except Exception:
        raise HybridSearchError('hybrid search refused') from None


def _case_bound_scope(full_grants, case_scope, end):
    # The genuine existing case-scope intersection: the narrower
    # effective case value derived from the exact full principal
    # anchor and the admitted case declaration, with no additional
    # restriction; bounded meter work under the clipped deadline.
    def check():
        pin_eligibility._still_within(end)

    meter = stage_loss._Meter()
    meter.check = check
    try:
        _, effective, restricted = stage_loss._admit_authority(
            full_grants, None, case_scope, meter, check)
    except Exception:
        raise pin_eligibility._Refused() from None
    if restricted is not None or type(effective) is not provenance_records.Grants:
        raise pin_eligibility._Refused()
    return effective


def _search_pinned(admission, owner, text, payload, space, definition, policy,
                   execution, dense_k, lexical_k, cap, k, deadline_ms, trace,
                   *, case_bytes=None, case_id=None):
    # Fixed private entry: exact admission and exact owner only; the
    # new public case entry selects the fixed internal case path,
    # which admits the bounded canonical dataset and derives the case
    # question and effective grants before guard custody.
    if type(admission) is not PolicyRequestAdmission or type(owner) is not PinOwner:
        raise pin_eligibility._Refused()
    if not pin_eligibility._deadline_accepted(deadline_ms):
        raise pin_eligibility._Refused()
    case_bound = case_bytes is not None
    if case_bound:
        if type(case_bytes) is not bytes or not 1 <= len(case_bytes) <= 16777216:
            raise pin_eligibility._Refused()
        if type(case_id) is not str or not 1 <= len(case_id) <= 128:
            raise pin_eligibility._Refused()
    # One bounded 1..30000 ms operation deadline clipped to the current
    # request lifetime; the request end is never reset or extended.
    end = min(time.monotonic() + deadline_ms / 1000.0, admission._end)
    pin_eligibility._still_within(end)
    # Pure admission: the isolated selected-policy snapshot and the
    # admitted principal's exact full bound grants (verified scope),
    # before any owner custody or I/O.
    policy_snapshot = pin_eligibility._isolated_policy_snapshot(admission)
    pin_eligibility._still_within(end)
    anchor = pin_eligibility._bounded_admission(
        pin_eligibility._admitted_principal_grants(
            policy_snapshot, admission.principal_id))
    full_grants = pin_eligibility._bound_grants(admission, anchor)
    pin_eligibility._still_within(end)
    if case_bound:
        # Fixed internal case path: the bounded canonical dataset is
        # admitted under the genuine parser through the same clipped
        # absolute budget; the exact admitted case question and the
        # narrower effective case value come only from the admitted
        # dataset and the genuine existing case-scope intersection
        # over the exact full anchor, with no additional restriction,
        # before guard custody; a missing or invalid case refuses
        # without widening, and the full anchor stays carried for the
        # final detached authority comparison.
        remaining_ms = int((end - time.monotonic()) * 1000)
        if remaining_ms < 1:
            raise pin_eligibility._Refused()
        try:
            dataset = evaluation_dataset.admit(
                case_bytes, deadline_ms=min(remaining_ms, 30000))
        except Exception:
            raise pin_eligibility._Refused() from None
        pin_eligibility._still_within(end)
        case = next((c for c in dataset.cases if c.case_id == case_id), None)
        if case is None:
            raise pin_eligibility._Refused()
        pin_eligibility._still_within(end)
        text = case.question
        grants = _case_bound_scope(full_grants, case.scope, end)
        pin_eligibility._still_within(end)
    else:
        # Legacy path: the principal's exact admitted scope, unchanged.
        grants = full_grants
    # One real nonblocking owner guard, held through the entire span.
    pin_eligibility._borrowed_owner(owner)
    original_end = None
    try:
        if owner.op is None or owner.state != 'ACTIVE':
            raise pin_eligibility._Refused()
        original_end = owner.op.end
        owner.op.end = end
        # In-memory held capture verification only, no I/O; the
        # captured membership is the only scope material this span
        # evaluates.
        _, _, membership, _ = pin_eligibility._held_capture(owner)
        # The originally held PinData bound before the body; the final
        # full revalidation compares against it, not a newly read alias.
        held = owner.value
        pin_eligibility._still_within(end)
        # O1: the first genuine current observation, after pure
        # admission, nonblocking owner custody and in-memory capture
        # verification, before captured scope use, with no
        # association, catalog or source I/O.
        pin_eligibility._genuine_recheck(admission, end)
        pin_eligibility._still_within(end)
        # The genuine isolated policy and captured membership scope
        # rules: an unavailable or unusable scope refuses before any
        # catalog or source I/O.
        if pin_eligibility._scope_refused(policy_snapshot, membership, grants, None):
            raise pin_eligibility._Refused()
        pin_eligibility._still_within(end)
        # Live namespace and pin association before the shared body;
        # the root is the actual association's validated root string,
        # not the held root file descriptor.
        owner._association()
        pin_eligibility._still_within(end)
        result = _search(owner.originals, owner.derived, owner.op.path,
                         held.data.snapshot_id, text, payload, space, definition,
                         policy, execution, grants, None, dense_k, lexical_k, cap, k,
                         deadline_ms, trace, owner=owner, admission=admission, end=end,
                         held=held)
        # O5: after the final actual pin association/full revalidation
        # and its post-load association, with the final exact authority
        # check and the true remaining deadline, before usable return.
        pin_eligibility._genuine_recheck(admission, end)
        if pin_eligibility._bound_grants(admission, full_grants) != full_grants:
            raise pin_eligibility._Refused()
        pin_eligibility._still_within(end)
        return result
    finally:
        if original_end is not None:
            owner.op.end = original_end
        owner.guard.release()


def search_pinned_case(admission, owner, dataset_bytes, case_id, query_payload, *,
                       query_space_id, query_definition_fingerprint, query_policy_id,
                       query_execution_fingerprint, dense_k=60, lexical_k=60,
                       partition_cap=60, k=60, deadline_ms=30000, trace=False):
    """One fixed private case-bound held-pin route through the real hybrid search.

    Selects the fixed internal case path of the one shared
    :func:`search_pinned` body: the exact admitted current
    selected-policy request (``private_policy_request.
    PolicyRequestAdmission``), the exact active operator-owned pin
    (``raw_snapshot_pin.PinOwner``), bounded canonical
    text-evaluation dataset bytes and one exact case ID.  The case
    question and the narrowed effective scope come only from the
    genuinely admitted dataset and its case declaration; the caller
    supplies no text, grants, restrictions, stores, root, snapshot
    ID, provider, callable, alternate clock or supplied_bytes.  The
    dataset input is validated as exact canonical dataset bytes at
    the entry: a None dataset or any other non-bytes value receives
    this entry's fixed content-free refusal before the shared body,
    before owner custody, before the first genuine observation,
    before any live namespace association and before any protected
    dispatch.  The
    dataset is admitted through the genuine canonical parser under
    the same clipped absolute budget, and the narrower effective
    case value is derived through the genuine existing case-scope
    intersection from the exact full principal anchor with no
    additional restriction, before guard custody.  The full
    principal immutable policy-derived value is carried separately
    for the detached current authority comparisons, while the
    effective value serves the actual eligibility and the engines,
    including the authority hash bound to the result.  A missing or
    invalid case, or an unavailable partition inside the actual
    effective readable scope, refuses before the first catalog; an
    unavailable partition outside that scope does not block the
    unaffected scope, and the scope is never widened.  The same
    private preparation, one real nonblocking owner guard held
    through the one existing hybrid body, live association and
    ownership span, and the five genuine current observations at the
    precisely named cuts O1 through O5 are reused unchanged; the
    span never calls ``PinOwner.check`` or re-enters the borrowed
    preparation guard, and the private operation does not acquire,
    close or return ownership of the input pin.  One original
    absolute operation deadline, bounded to the accepted 1..30000 ms
    reader range, is clipped to the current request lifetime and
    anchors the owner operation's ``op.end`` only while held,
    restoring its original exact value in a finally before guard
    release on success, ordinary refusal and interruption.  Scope
    drift, expired budget and late usable results refuse throughout;
    no second retrieval or duplicate engine loop happens.  The
    public :func:`search` and :func:`search_pinned` signatures,
    normal deadlines, the legacy call shape and every original
    caller path stay exact; this route exposes one fixed content-free
    ordinary refusal and preserves a non-Exception interruption
    object by identity.
    """
    try:
        _check(type(trace) is bool)
        # Exact nominal case input: the bounded canonical dataset
        # must already be exact dataset bytes.  A None dataset (the
        # legacy sentinel of the shared body) or any other non-bytes
        # value is refused here, before the shared body can interpret
        # the sentinel, before owner custody, before the first
        # genuine observation and before any live namespace
        # association or protected dispatch.
        _check(type(dataset_bytes) is bytes)
        return _search_pinned(admission, owner, None, query_payload, query_space_id,
                              query_definition_fingerprint, query_policy_id,
                              query_execution_fingerprint, dense_k, lexical_k,
                              partition_cap, k, deadline_ms, trace,
                              case_bytes=dataset_bytes, case_id=case_id)
    except Exception:
        raise HybridSearchError('hybrid search refused') from None


def search_enriched(source, text, query_payload, *, query_space_id,
                    query_definition_fingerprint, query_policy_id,
                    query_execution_fingerprint, grants, restrictions=None,
                    dense_k=60, lexical_k=60, partition_cap=60, k=60,
                    deadline_ms=120000):
    """Compose the fixed enriched modalities over one admitted catalog.

    The family is fixed in source: only a materialized
    ``raw_snapshot_catalog.EnrichedCatalog`` (the actual admitted
    original-backed enriched catalog over the actual finalized
    published directory) is accepted, through the shared fixed enriched
    gate (the actual parsed snapshot identity bound to the catalog
    snapshot ID, the exact final validation fingerprint of the frozen
    publisher, and the actual map and membership bytes against the
    fixed core descriptors).  The two modalities are the fixed enriched
    dense and lexical engines over the same declared candidate set and
    original scope; one eligible ordinal set computed from the admitted
    membership and the ordered row evidence must be consumed exactly by
    both.  The composition reuses the existing rank-fusion
    contribution and tie-break behavior and is bound to the exact
    enriched snapshot, catalog and canonical query context.  The
    public :func:`search`, :func:`search_pinned` and
    :func:`search_pinned_case` signatures, normal deadlines and every
    original caller path stay exact.  Input data cannot select a
    parser, ranking algorithm or trusted owner.
    """
    try:
        return _search_enriched(source, text, query_payload, query_space_id,
                                query_definition_fingerprint, query_policy_id,
                                query_execution_fingerprint, grants, restrictions,
                                dense_k, lexical_k, partition_cap, k, deadline_ms)
    except Exception:
        raise HybridSearchError('hybrid enriched search refused') from None


def _search_enriched(source, text, payload, space, definition, policy, execution,
                     grants, restrictions, dense_k, lexical_k, cap, k, deadline_ms):
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    end = time.monotonic() + deadline_ms / 1000

    def remaining():
        ms = math.floor((end - time.monotonic()) * 1000)
        _check(ms > 0)
        return min(ms, 120000)

    return _enriched_hybrid(source, text, payload, space, definition, policy, execution,
                            grants, restrictions, dense_k, lexical_k, cap, k,
                            remaining=remaining)


def _enriched_hybrid(source, text, payload, space, definition, policy, execution,
                     grants, restrictions, dense_k, lexical_k, cap, k,
                     *, remaining, product=None, end=None, admitted=None,
                     materialized_id=None):
    """The one enriched hybrid body shared by the public legacy entry
    and the private selected product entry: the cheap query, vector
    and authority preflight, the full core and membership catalog
    admission, the route's candidate selection, the modality
    eligibility and result verification and the fixed fusion
    composition, all under the same cooperative deadline carried by
    ``remaining``.  The explicit private selected inputs (``product``,
    ``end``, ``admitted`` and ``materialized_id``) express the only
    route differences: the ordinary route admits the full catalog
    after the cheap preflight over the full reader allowance and
    dispatches to the ordinary scorers with the legacy query
    identity; the private route has already performed the exact
    catalog preflight, admission and materialized identity rebind
    before entering the body (``admitted`` carries that checked
    context), and it selects the retained product/ordinal candidate
    set, fixes the new query identity and dispatches to the private
    selected scorers."""
    for value, prefix in ((space, ''), (definition, 'sha256:'), (policy, ''), (execution, '')):
        _check(type(value) is str and re.fullmatch(re.escape(prefix) + r'[0-9a-f]{64}', value))
    _check(all(type(value) is int and 1 <= value <= 60 for value in (dense_k, lexical_k, cap, k)))
    _check(type(text) is str and len(text) <= 8192)
    text_bytes = text.encode('utf-8')
    _check(len(text_bytes) <= 32768 and type(payload) is bytes and len(payload) == 4096)
    grants, restrictions = lexical._authority(grants, restrictions)
    _check(grants is not None)
    authority_pair = [grants.model_dump(mode='json'),
                      None if restrictions is None else restrictions.model_dump(mode='json')]
    authority_sha = _sha(_wire(authority_pair))
    remaining()
    for package, version in (('numpy', '2.5.4'), ('bm25s', '0.2.14'), ('scipy', '1.18.1')):
        _check(importlib.metadata.version(package) == version)
    import numpy as np

    _check(np.__version__ == '2.5.4')
    query = np.frombuffer(payload, dtype='<f4')
    _check(bool(np.isfinite(query).all()) and abs(float(np.linalg.norm(query)) - 1) <= 1e-4)
    text_sha, payload_sha = _sha(text_bytes), _sha(payload)
    if admitted is None:
        # The enriched family is admitted through the shared fixed
        # gate, which binds each materialized row to its verified
        # canonical entry scope bytes and returns the one checked
        # scope per ordinal.
        snapshot_id, core, mapping, scopes = dense._admitted_enriched_core(source)
        analyzer_id = core['analyzer']['fingerprint']
        # One eligible ordinal set from the admitted membership and
        # the ordered row evidence under the one checked scope; both
        # modalities must consume exactly it.
        eligible = {}
        eligible_ordinals = set()
        for declaration in mapping.rows:
            scope = scopes[declaration.ordinal]
            if fusion._allowed(scope, grants, restrictions):
                eligible[declaration.partition_id] = eligible.get(declaration.partition_id,
                                                                 0) + 1
                eligible_ordinals.add(declaration.ordinal)
        query_id = _sha(_wire(dict(kind='enriched-hybrid-query/v1', snapshot_id=snapshot_id,
                                   catalog_id=source.catalog_id, query_text_sha256=text_sha,
                                   query_payload_sha256=payload_sha, query_space_id=space,
                                   query_definition_fingerprint=definition,
                                   query_policy_id=policy,
                                   query_execution_fingerprint=execution,
                                   authority_sha256=authority_sha,
                                   dense_k=dense_k, lexical_k=lexical_k,
                                   partition_cap=cap, k=k)))
        dr = dense.search_enriched(source, payload, query_space_id=space,
                                   query_definition_fingerprint=definition,
                                   query_policy_id=policy,
                                   query_execution_fingerprint=execution, grants=grants,
                                   restrictions=restrictions,
                                   k=dense_k, partition_cap=cap, deadline_ms=remaining())
    else:
        # The private route's checked context: the parsed snapshot
        # identity, the admitted row map, the one checked scope per
        # ordinal and the analyzer fingerprint, after the exact
        # catalog preflight, admission and materialized identity
        # rebind performed before entering the body.
        snapshot_id, mapping, scopes, analyzer_id = admitted
        # One candidate set through the existing retained metadata
        # narrowing: the verified original Source metadata of each
        # row and the actual current grants and restrictions over the
        # exact admitted catalog.  The typed owner's validated
        # product is the only product authority, and nothing is
        # inferred from the corpus, title or source path.
        narrowing = retained_scope.narrow_retained_enriched_scope(
            source, grants, restrictions,
            retained_scope.RetainedScopeSelection(tuple(range(len(source.rows))),
                                                  product=product),
            expected_catalog_id=source.catalog_id, end=end)
        # The narrowed result verifies against the same bound
        # context: the parsed snapshot identity, the exact canonical
        # materialized catalog identity and the exact requested
        # product.
        _check(
            (narrowing.snapshot_id, narrowing.catalog_id, narrowing.product)
            == (snapshot_id, materialized_id, product)
        )
        selected_ordinals = tuple(row.ordinal for row in narrowing.rows)
        _check(len(selected_ordinals) <= 4096
               and tuple(sorted(set(selected_ordinals))) == selected_ordinals)
        # This route's eligible ordinals are exactly its narrowed
        # selection: the current grants and restrictions were already
        # applied by the retained metadata narrowing, so the same
        # shared result verification consumes this set.
        eligible_ordinals = set(selected_ordinals)
        # The resulting row identities are validated through the
        # current hybrid catalog admission: the admitted mapping row,
        # the one checked scope per ordinal and the admitted chunk
        # bound to the declared revision.
        by_ordinal = {}
        for declaration in mapping.rows:
            _check(declaration.ordinal not in by_ordinal)
            by_ordinal[declaration.ordinal] = declaration
        _check(set(by_ordinal) == set(range(len(source.rows))))
        eligible = {}
        for entry in narrowing.rows:
            remaining()
            _check(0 <= entry.ordinal < len(source.rows))
            declaration = by_ordinal[entry.ordinal]
            row = source.rows[entry.ordinal]
            _check(
                (entry.ordinal, entry.partition_id, entry.chunk_id, entry.revision_id,
                 entry.representation_id)
                == (declaration.ordinal, declaration.partition_id, declaration.chunk_id,
                    declaration.revision_id, declaration.representation_id)
                and scopes[entry.ordinal].revision_id == entry.revision_id
                and row.representation_id == entry.representation_id
            )
            chunk = provenance_records.admit_record('Chunk', row.chunk_bytes)
            _check((chunk.chunk_id, chunk.revision_id) == (entry.chunk_id, entry.revision_id))
            eligible[entry.partition_id] = eligible.get(entry.partition_id, 0) + 1
        # The new query identity binds the exact validated product
        # and the canonical selected set; the original authority and
        # source fingerprints stay intact.
        query_id = _sha(_wire(dict(kind='enriched-hybrid-product-query/v1',
                                   snapshot_id=snapshot_id,
                                   catalog_id=source.catalog_id,
                                   query_text_sha256=text_sha,
                                   query_payload_sha256=payload_sha,
                                   query_space_id=space,
                                   query_definition_fingerprint=definition,
                                   query_policy_id=policy,
                                   query_execution_fingerprint=execution,
                                   authority_sha256=authority_sha,
                                   dense_k=dense_k, lexical_k=lexical_k,
                                   partition_cap=cap, k=k,
                                   product=product,
                                   selected_ordinals=list(selected_ordinals))))
        dr = dense._search_enriched_selected(
            source, source.catalog_id, selected_ordinals, payload,
            query_space_id=space, query_definition_fingerprint=definition,
            query_policy_id=policy, query_execution_fingerprint=execution,
            grants=grants, restrictions=restrictions,
            k=dense_k, partition_cap=cap, deadline_ms=remaining())
    remaining()
    _check(type(dr) is dense.DenseResult and
           (dr.snapshot_id, dr.catalog_id, dr.query_payload_sha256, dr.query_origin,
            dr.qualification) == (snapshot_id, source.catalog_id, payload_sha,
                                  'SUPPLIED_UNVERIFIED', 'NOT_QUALIFIED'))
    # The dense partition eligibility is exactly the one computed
    # eligible set, and no hit may fall outside it.
    _check([c.partition_id for c in dr.allowed_partition_counts] ==
           sorted(c.partition_id for c in dr.allowed_partition_counts))
    _check({c.partition_id: c.eligible for c in dr.allowed_partition_counts} == eligible)
    _check(dr.eligible == len(eligible_ordinals))
    _check(all(h.ordinal in eligible_ordinals for h in dr.hits))
    remaining()
    if admitted is None:
        lr = lexical.search_enriched(source, text, grants=grants,
                                     restrictions=restrictions, k=lexical_k,
                                     partition_cap=cap, deadline_ms=remaining())
    else:
        lr = lexical._search_enriched_selected(
            source, text, source.catalog_id, selected_ordinals,
            grants=grants, restrictions=restrictions,
            k=lexical_k, partition_cap=cap, deadline_ms=remaining())
    remaining()
    _check(type(lr) is lexical.LexicalResult and
           (lr.snapshot_id, lr.catalog_id, lr.query_text_sha256,
            lr.analyzer_fingerprint, lr.backend, lr.method) ==
           (snapshot_id, source.catalog_id, text_sha, analyzer_id,
            'bm25s-lucene/0.2.14/2.5.4/1.18.1', 'lucene'))
    # The lexical partition eligibility is the same one computed
    # eligible set, and no hit may fall outside it.
    _check([c.partition_id for c in lr.partitions] ==
           sorted(c.partition_id for c in lr.partitions))
    _check({c.partition_id: c.eligible for c in lr.partitions} == eligible)
    _check(lr.eligible == len(eligible_ordinals))
    _check(all(h.ordinal in eligible_ordinals for h in lr.hits))
    _check(dr.trace is None and lr.trace is None)
    return _fuse_enriched(source, snapshot_id, query_id, text_sha, payload_sha,
                          authority_sha, scopes, grants, restrictions, dr, lr,
                          k, remaining)


def _fuse_enriched(source, snapshot_id, query_id, text_sha, payload_sha,
                   authority_sha, scopes, grants, restrictions, dr, lr, k,
                   remaining):
    """The one fixed fusion composition over the two admitted enriched
    modality results, shared by every enriched hybrid entry: the full
    row identity recheck against the one checked scope per ordinal, the
    contribution and deterministic tie-break, the top-k fusion evidence
    and the final result, all under the same cooperative deadline."""
    candidates = {}
    representations = {}
    for ranking, modality in ((dr, 'dense'), (lr, 'lexical')):
        for hit in ranking.hits:
            remaining()
            _check(hit.ordinal < len(source.rows))
            row = source.rows[hit.ordinal]
            declaration = json.loads(row.declaration_bytes)
            chunk = provenance_records.admit_record('Chunk', row.chunk_bytes)
            scope = scopes[hit.ordinal]
            _check((declaration['ordinal'], declaration['partition_id'], declaration['chunk_id'],
                    declaration['revision_id'], declaration['representation_id']) ==
                   (hit.ordinal, hit.partition_id, hit.chunk_id, hit.revision_id,
                    hit.representation_id))
            _check((chunk.chunk_id, chunk.revision_id, row.representation_id) ==
                   (hit.chunk_id, hit.revision_id, hit.representation_id))
            _check(fusion._allowed(scope, grants, restrictions))
            _check(hit.representation_id not in representations or
                   representations[hit.representation_id] == hit.ordinal)
            representations[hit.representation_id] = hit.ordinal
            if hit.ordinal not in candidates:
                candidates[hit.ordinal] = [hit, row, None, None]
            item = candidates[hit.ordinal]
            _check(item[0].partition_id == hit.partition_id and item[0].chunk_id == hit.chunk_id
                   and item[0].revision_id == hit.revision_id
                   and item[0].representation_id == hit.representation_id and item[1] is row)
            item[2 if modality == 'dense' else 3] = hit.rank
    remaining()
    scored = []
    for hit, row, dense_rank, lexical_rank in candidates.values():
        remaining()
        score = sum(fusion._contribution(rank)
                    for rank in (dense_rank, lexical_rank) if rank is not None)
        _check(math.isfinite(score) and score > 0)
        scored.append((hit, row, dense_rank, lexical_rank, score))
    scored.sort(key=lambda x: (-x[4], x[0].chunk_id, x[0].revision_id, x[0].representation_id))
    hits = []
    for rank, (entry, row, dense_rank, lexical_rank, score) in enumerate(scored[:k], 1):
        remaining()
        actual = source.rows[entry.ordinal]
        declaration = json.loads(actual.declaration_bytes)
        scope = scopes[entry.ordinal]
        _check(actual is row and (declaration['ordinal'], declaration['partition_id'],
               declaration['chunk_id'], declaration['revision_id'],
               declaration['representation_id'])
               == (entry.ordinal, entry.partition_id, entry.chunk_id, entry.revision_id,
                   entry.representation_id) and fusion._allowed(scope, grants, restrictions))
        hits.append(fusion.Hit(entry.ordinal, entry.partition_id, entry.chunk_id,
                               entry.revision_id, entry.representation_id, actual.scope_bytes,
                               actual.chunk_bytes, dense_rank, lexical_rank, score, rank))
    fr = fusion.FusionResult(snapshot_id, source.catalog_id, query_id, 'SUPPLIED_UNVERIFIED',
                             'NOT_QUALIFIED', 'COMPLETE', 'COMPLETE', False, tuple(hits),
                             len(dr.hits), len(lr.hits), len(scored),
                             sum(1 for x in scored if x[2] is not None and x[3] is not None),
                             len(hits), len(scored) > k)
    result = HybridResult(snapshot_id, source.catalog_id, query_id, text_sha, payload_sha,
                          authority_sha, 'SUPPLIED_UNVERIFIED', 'NOT_QUALIFIED', dr, lr, fr)
    remaining()
    return result


def _search_enriched_product(source, expected_catalog_id, product, text, query_payload,
                             *, query_space_id, query_definition_fingerprint,
                             query_policy_id, query_execution_fingerprint, grants,
                             restrictions=None, dense_k=60, lexical_k=60,
                             partition_cap=60, k=60, deadline_ms=120000):
    """Private enriched hybrid entry over the typed owner's validated product.

    The typed owner has already established the requested product and the
    current policy: the entry is bound to the exact existing admitted
    catalog by the caller's expected canonical sha256 catalog ID,
    re-verified under the one operation end before either scorer against
    the exact canonical identity of the actually materialized catalog
    data through the existing catalog identity computation, so identical
    same-shaped declared and expected IDs cannot label different
    materialized data, and composes one candidate set through the
    verified original Source metadata and the actual current grants and
    restrictions using the existing retained metadata narrowing, the
    validated product being the only product authority and nothing
    inferred from the corpus, title or source path.  The exact catalog is
    bound, the narrowed result's snapshot, catalog and exact product
    verify against that same bound context, and the resulting row
    identities are validated through the current hybrid catalog
    admission.  The same canonical sorted ordinal tuple is carried into
    both private enriched scorer entries before either engine forms a
    matrix or BM25 index or applies per-partition and global caps; each
    modality's eligible partition counts are derived from the selected
    set, verified against the actual modality result, and every returned
    ordinal is restricted to that same selected set.  The new query
    identity binds the exact validated product and the canonical
    selected set, keeping the original authority and source fingerprints
    intact; the public :func:`search_enriched` signature, the legacy
    enriched query identity and every existing caller path stay exact.
    The legacy public entry and this private entry share the one
    enriched hybrid body for the request and query vector admission,
    the authority normalization, the modality eligibility and result
    verification and the fusion; this private route's only
    differences are the pre-body exact catalog preflight, admission
    and materialized identity rebind, and the retained product/ordinal
    selection, the new query identity and the selected scorer
    dispatch, passed to the shared body as explicit private inputs,
    while the legacy route keeps its cheap preflight before the full
    core and membership admission.  The one operation deadline is
    established before the candidate set is composed and charged to
    every admission and scoring stage; an explicit empty selection
    performs no scoring and yields the honest empty result.  No
    current policy provider, reranker transport, attached query owner
    or normal route work is accepted here.
    """
    try:
        return _enriched_product(source, expected_catalog_id, product, text,
                                 query_payload, query_space_id,
                                 query_definition_fingerprint, query_policy_id,
                                 query_execution_fingerprint, grants, restrictions,
                                 dense_k, lexical_k, partition_cap, k, deadline_ms)
    except Exception:
        raise HybridSearchError('hybrid enriched product search refused') from None


def _enriched_product(source, expected_catalog_id, product, text, payload,
                      space, definition, policy, execution, grants, restrictions,
                      dense_k, lexical_k, cap, k, deadline_ms):
    # The one operation deadline is established before the candidate
    # set is composed; the composition and both private scorer entries
    # are charged to it through the true remaining time.
    started = time.monotonic()
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    end = started + deadline_ms / 1000

    def remaining():
        ms = math.floor((end - time.monotonic()) * 1000)
        _check(ms > 0)
        return min(ms, 120000)

    # The exact admitted catalog: the fixed enriched family and the
    # expected canonical sha256 catalog ID admitted on both sides
    # before equality bind the entry to the same admitted catalog
    # before any candidate custody.
    _check(type(source) is catalog.EnrichedCatalog)
    _check(
        type(expected_catalog_id) is str
        and re.fullmatch(r'sha256:[0-9a-f]{64}', expected_catalog_id) is not None
        and type(source.catalog_id) is str
        and re.fullmatch(r'sha256:[0-9a-f]{64}', source.catalog_id) is not None
        and expected_catalog_id == source.catalog_id
    )
    # The first deadline observation is after the catalog identity
    # preflight and before the candidate set is composed.
    remaining()
    # The current hybrid catalog admission: the shared fixed enriched
    # gate binds each materialized row to its verified canonical entry
    # scope bytes and returns the one checked scope per ordinal.
    snapshot_id, core, mapping, scopes = dense._admitted_enriched_core(source)
    analyzer_id = core['analyzer']['fingerprint']
    # The exact canonical materialized catalog identity: the existing
    # catalog identity computation over the actually materialized
    # catalog data re-binds the expected ID to the real admitted
    # material under the one operation end before either scorer, so
    # identical same-shaped declared and expected IDs cannot label
    # different materialized data.
    materialized_id = catalog._enriched_catalog_identity(
        source.snapshot_id, source.core_bytes, source.row_map_bytes,
        source.membership_bytes, source.revisions, source.dependencies,
        source.blocks, source.rows
    )
    _check(expected_catalog_id == source.catalog_id == materialized_id)
    # The private route's checked context is passed to the one
    # shared body as explicit private selected inputs; the body
    # performs the cheap preflight, the retained product/ordinal
    # candidate work and the selected scorer dispatch under the same
    # cooperative deadline.
    remaining()
    return _enriched_hybrid(source, text, payload, space, definition, policy, execution,
                            grants, restrictions, dense_k, lexical_k, cap, k,
                            remaining=remaining, product=product, end=end,
                            admitted=(snapshot_id, mapping, scopes, analyzer_id),
                            materialized_id=materialized_id)
