"""Private trusted current query-policy provider evidence (PAR-014).

Offline and fully synthetic: every root is a private disposable temporary
directory owned by the test and every byte is generated here; no real
protected path, supplied caller bytes, network route, model or service is
touched.  The policy side uses an actual PolicyCaptureReader and a genuine
request_current_view admission (the test-side wire emitter is an independent
re-derivation of the typed component grammar).  The pin side uses a real
PinOwner enriched acquisition over governed synthetic input: real
original/derived store objects, a real private store namespace, a real
canonical enriched pointer, real lock and association steps, and real
canonical enriched core, row-map and membership bytes with real digests.

Explicit substituted source-loading boundary (controlled lower load): the
full-dataset enriched fixture is unavailable in this environment, so the
test-local delegate replaces only
raw_snapshot_directory.load_enriched_directory during test preparation.  It
returns the real BoundEnrichedSnapshotData built from the same real bytes
(real canonical enriched core, row-map and membership admission plus the real
final-core verification run by the genuine enriched directory route); no
dense or lexical partition payload is loaded, no originals-backed rebuild
runs and no directory walk happens, and the pass-through owner declarations
are ignored at this controlled lower-load boundary.  The pin owner's
acquisition, ownership, capture association and cleanup remain real, and the
provider under test performs no snapshot reload, source access or index
work, which the counting wrappers and canaries witness directly.

The trusted question identity (through the existing exact bounded query
text check before hashing under the original end) and the exact admitted
operation tuple of the verified selected-policy principal are bound at
preparation; the preparation requires the verified reader grant covering
search plus sources:read or answer plus sources:read, so a source-only
admission refuses at preparation without a usable provider, and every
invoked boundary requires the internal query's existing exact search
operation: a distinct question identity, a detached or inconsistent
retained membership record and a wrong operation each release no authority
with the fixed input-free refusal.  One real finalized enriched
directory, one exact current policy and the ordinary retained query (the
existing dual and session helpers) show the unaffected selection served and
the affected selection refused with the conservative scope unavailability,
and the refusal latches nothing.  The genuine operation controls are
end-to-end: the real selected answer-only policy composed through the
trusted online-operation fixed-end entry with required operations (answer,
sources:read) runs the actual retained query with the internal search
observations asserted, and the actually selected source-only policy with
the current reader's nominal admission refuses at preparation with no
usable provider.

Counting wrappers delegate the real reader, owner, acquisition and authority
functions at the intended boundaries (real bound methods are always taken
from the class, so reinstalls never wrap a prior wrapper).  Baseline NOT_RUN.
DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import re
import pytest
import time
from pathlib import Path
from types import SimpleNamespace

from slaif_raggedized_helper import (
    derived_store,
    private_online_operation_admission,
    private_policy_capture,
    private_policy_request,
    raw_lexical_search,
    raw_snapshot_directory,
    raw_snapshot_files,
    raw_snapshot_membership,
    raw_snapshot_pin,
    raw_snapshot_rows,
    raw_snapshot_selection,
    schema,
    source_admission,
    technical_analyzer,
)
from slaif_raggedized_helper import private_online_query_authority as poqa
from slaif_raggedized_helper import raw_snapshot_publication as publication
from slaif_raggedized_helper import raw_snapshot_query as q
from slaif_raggedized_helper.embedding_vectors import POLICY_ID
from slaif_raggedized_helper.provenance_records import Restrictions, admit_record

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_enriched_snapshot_query_composition import (  # noqa: E402
    TEXT,
    _acquire,
    _bound_builder,
    _rows_ids,
    _session,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    select,
)
from test_owned_enriched_dual_partition_composition import dual  # noqa: E402, F401
from test_parent_request_seam_composition import GRANTS_OK  # noqa: E402

# ------------------------------------------------------------- constants

_MAGIC = b"slaif-supplied-policy-view-v1\n"
_SUPPLIED = b"synthetic-supplied-" + b"a" * 24  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(_SUPPLIED).digest()
OPERATIONS = ("search", "sources:read")
CORPORA = ("corpus-a",)
VERSIONS = ("v1",)
LABELS = ("label-a", "label-b", "label-c")
DOC_A, DOC_B, DOC_C = "doc-1", "doc-2", "doc-3"
WITHDRAWN = ("sha256:" + "0" * 63 + "e",)
_SPACE_ID = "1" * 64
_DEF_FINGERPRINT = "sha256:" + "2" * 64
_REP_POLICY = "3" * 64
_QUERY_POLICY = "4" * 64
_QUERY_EXEC = "5" * 64
_CHUNK_POLICY = "6" * 64

GRANTS = admit_record(
    "Grants",
    {"schema_version": 1, "corpora": CORPORA, "versions": VERSIONS, "labels": LABELS},
)
_EMPTY_RESTRICTIONS = Restrictions(schema_version=1, corpora=(), versions=())


def _revision(index: int) -> str:
    return "sha256:" + format(0x1000 + index, "064x")


def _enc(value) -> bytes:
    return json.dumps(
        value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    ).encode("ascii")


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _scope_map(document_id, revision, corpus="corpus-a", version="v1", labels=("label-a",)):
    return dict(
        schema_version=1,
        document_id=document_id,
        revision_id=revision,
        corpus=corpus,
        version=version,
        labels=list(labels),
        processing_approved=True,
        redistribution_rights="allowed",
    )


def _entry(document_id, revision, bundle, *, corpus="corpus-a", version="v1", labels=("label-a",)):
    scope = _scope_map(document_id, revision, corpus, version, labels)
    return dict(
        revision_id=revision,
        extraction_id="sha256:" + format(0x2000 + bundle, "064x"),
        bundle_container_id=format(0x3000 + bundle, "064x"),
        bundle_metadata_sha256=format(0x4000 + bundle, "064x"),
        chunk_policy_fingerprint=_CHUNK_POLICY,
        source_scope_sha256=schema.fingerprint(
            {"kind": "embedding-source-scope-v1", "scope": scope}
        )[7:],
        partition_id=schema.fingerprint(
            {"schema": 1, "corpus": corpus, "version": version, "labels": list(labels)}
        ),
        scope=scope,
        ordinals=[],
    )


# Admitted zero-row entries on three distinct partitions, in canonical
# (sorted revision) order; A and B sit inside the granted corpus/version and
# are label-covered, C sits in an ungranted corpus.  Every entry is a zero-row
# retained membership entry (ordinals empty).
ENTRY_A = _entry(DOC_A, _revision(0), 0, labels=("label-a",))
ENTRY_B = _entry(DOC_B, _revision(1), 1, labels=("label-b",))
ENTRY_C = _entry(DOC_C, _revision(2), 2, corpus="corpus-x", labels=("label-c",))
_HASH_A, _HASH_B, _HASH_C = (e["source_scope_sha256"] for e in (ENTRY_A, ENTRY_B, ENTRY_C))
_REV_A, _REV_B, _REV_C = (e["revision_id"] for e in (ENTRY_A, ENTRY_B, ENTRY_C))
_PART_A = ENTRY_A["partition_id"]
_PART_B = ENTRY_B["partition_id"]
_PART_C = ENTRY_C["partition_id"]

PAIRS_ALL = [
    (DOC_A, [(_REV_A, _HASH_A)]),
    (DOC_B, [(_REV_B, _HASH_B)]),
    (DOC_C, [(_REV_C, _HASH_C)]),
]
PAIRS_B_STALE = [
    (DOC_A, [(_REV_A, _HASH_A)]),
    (DOC_B, [(_REV_B, "0" * 64)]),  # same-grant document pair withdrawal
    (DOC_C, [(_REV_C, _HASH_C)]),
]


# ---------------------------------------------------------- wire fixtures


def _render_selection(generation, wire_bytes, wire_sha256):
    return json.dumps(
        {
            "generation": generation,
            "kind": "slaif-current-policy-selection-v1",
            "schema": 1,
            "wire_bytes": wire_bytes,
            "wire_sha256": wire_sha256,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")


def _write_private(path, data, mode=0o400):
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    os.chmod(str(path), mode)


def _make_root(directory, generation, payload):
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    os.chmod(str(directory), 0o700)
    digest = _digest(payload)
    _write_private(
        directory / "current-policy.json", _render_selection(generation, len(payload), digest)
    )
    _write_private(directory / (digest + ".bin"), payload)
    return directory


def _replace_selection(root, generation, payload):
    # Trusted-writer fixture role: publish a new selected record.
    root = Path(root)
    repl = root.parent / ("swap-" + str(generation) + ".json")
    _write_private(repl, _render_selection(generation, len(payload), _digest(payload)))
    os.replace(str(repl), str(root / "current-policy.json"))


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    raw = text.encode("utf-8")
    return _u32(len(raw)) + raw


def encode_principal(principal_id, verifier, operations, corpora, versions, labels):
    parts = [_s(principal_id), _u32(32) + verifier, _u32(len(operations))]
    for operation in operations:
        parts.append(_s(operation))
    parts.append(_u32(1))
    for values in (corpora, versions, labels):
        parts.append(_u32(len(values)))
        for value in values:
            parts.append(_s(value))
    return b"".join(parts)


def encode_policy(principals, documents):
    """Independent test-side wire framing per the typed component grammar."""
    parts = [_MAGIC, _u32(1), _u32(len(principals))]
    for principal in principals:
        parts.append(encode_principal(*principal))
    parts.append(_u32(len(documents)))
    for document_id, pairs in documents:
        parts.append(_s(document_id))
        parts.append(_u32(len(pairs)))
        for revision_id, scope_digest in pairs:
            parts.append(_s(revision_id))
            parts.append(_s(scope_digest))
    return b"".join(parts)


def _payload(documents, operations=OPERATIONS):
    principals = [(PRINCIPAL_ID, VERIFIER, operations, CORPORA, VERSIONS, LABELS)]
    return encode_policy(principals, documents)


# ------------------------------------------------------- snapshot fixtures


def _enriched_row_map_bytes():
    return _enc(
        dict(
            schema=1,
            kind="slaif-enriched-row-map-v1",
            space_id=_SPACE_ID,
            definition_fingerprint=_DEF_FINGERPRINT,
            representation_policy_fingerprint=_REP_POLICY,
            chunk_policy_fingerprint=_CHUNK_POLICY,
            normalization_policy_id=POLICY_ID,
            rows=[],
        )
    )


def _enriched_membership_bytes(entries, row_map_bytes, withdrawn=WITHDRAWN):
    return _enc(
        dict(
            schema=1,
            kind="slaif-enriched-source-membership-v1",
            row_map_sha256=_digest(row_map_bytes),
            row_count=0,
            entries=entries,
            withdrawn_revisions=list(withdrawn),
            owner_references=[],
        )
    )


def _enriched_core_bytes(entries, row_map_bytes, membership_bytes, withdrawn=WITHDRAWN):
    return _enc(
        dict(
            schema=1,
            kind="slaif-enriched-snapshot-core-v1",
            representation="enriched",
            embedding=dict(
                space_id=_SPACE_ID,
                definition_fingerprint=_DEF_FINGERPRINT,
                query_policy_fingerprint=_QUERY_POLICY,
                query_execution_fingerprint=_QUERY_EXEC,
                corpus_execution_fingerprints=[],
                normalization_policy_id=POLICY_ID,
                precision_qualification_ref=None,
            ),
            analyzer=dict(
                fingerprint=technical_analyzer.analyzer_id(technical_analyzer.Policy())[7:],
                backend="bm25s-lucene",
                bm25s_version="0.2.14",
                numpy_version="2.5.4",
                scipy_version="1.18.1",
            ),
            chunk_policy_fingerprint=_CHUNK_POLICY,
            representation_policy_fingerprint=_REP_POLICY,
            sources=dict(
                active_revisions=sorted({e["revision_id"] for e in entries}),
                withdrawn_revisions=list(withdrawn),
            ),
            row_count=0,
            row_map_path="row_map.json",
            membership_path="membership.json",
            files=[
                dict(
                    path="membership.json",
                    role="source_membership",
                    schema="slaif-enriched-source-membership-v1",
                    bytes=len(membership_bytes),
                    sha256=_digest(membership_bytes),
                ),
                dict(
                    path="row_map.json",
                    role="row_map",
                    schema="slaif-enriched-row-map-v1",
                    bytes=len(row_map_bytes),
                    sha256=_digest(row_map_bytes),
                ),
            ],
            partitions=[],
            validation=dict(
                state="passed",
                validator_fingerprint=publication.ENRICHED_VERIFICATION_FINGERPRINT,
            ),
        )
    )


def _make_store(root, generation, snapshot_id, core_bytes, row_map_bytes, membership_bytes):
    root = Path(root)
    root.mkdir(mode=0o700)
    os.chmod(str(root), 0o700)
    snapshots = root / "snapshots"
    os.mkdir(str(snapshots), 0o700)
    os.chmod(str(snapshots), 0o700)
    _write_private(
        root / "current.json", raw_snapshot_selection._encode_enriched(generation, snapshot_id)
    )
    target = snapshots / snapshot_id[7:]
    os.mkdir(str(target), 0o700)
    os.chmod(str(target), 0o700)
    _write_private(target / ".core.json", core_bytes)
    _write_private(target / "membership.json", membership_bytes)
    _write_private(target / "row_map.json", row_map_bytes)
    os.chmod(str(target), 0o500)
    return root


def _make_delegate(data, counts):
    # Explicit substituted source-loading boundary (controlled lower load):
    # the genuine enriched directory route's real final-core verification
    # still runs over the returned data.core_bytes; only the full-dataset
    # partition load is skipped, which the provider never touches.  The
    # pass-through owner declarations are ignored at this boundary.

    def delegate(origins, derived_store, store_root, snapshot_id, **_passthrough):
        counts["load_enriched_directory"] += 1
        return data

    return delegate


# ---------------------------------------------------------- measurement


def _counts():
    return {
        "read_selection": 0,
        "load_enriched_directory": 0,
        "owner_check": 0,
        "owner_close": 0,
        "owner_acquire": 0,
    }


def _install_counting(monkeypatch, scenario):
    counts = scenario.counts
    reader = scenario.reader
    owner = scenario.owner
    real_read = private_policy_capture.PolicyCaptureReader.read_selection.__get__(
        reader, type(reader)
    )
    real_check = raw_snapshot_pin.PinOwner.check.__get__(owner, type(owner))
    real_close = raw_snapshot_pin.PinOwner.close.__get__(owner, type(owner))
    real_acquire = raw_snapshot_pin.PinOwner.acquire_selected_data.__get__(owner, type(owner))

    def counting_read(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read(*args, **kwargs)

    def counting_check(*args, **kwargs):
        counts["owner_check"] += 1
        return real_check(*args, **kwargs)

    def counting_close(*args, **kwargs):
        counts["owner_close"] += 1
        return real_close(*args, **kwargs)

    def counting_acquire(*args, **kwargs):
        counts["owner_acquire"] += 1
        return real_acquire(*args, **kwargs)

    monkeypatch.setattr(reader, "read_selection", counting_read)
    monkeypatch.setattr(owner, "check", counting_check)
    monkeypatch.setattr(owner, "close", counting_close)
    monkeypatch.setattr(owner, "acquire_selected_data", counting_acquire)


def _build(
    tmp_path, monkeypatch, counts, *, documents,
    operations=OPERATIONS, required_operations=None,
):
    entries = [ENTRY_A, ENTRY_B, ENTRY_C]
    row_map_bytes = _enriched_row_map_bytes()
    membership_bytes = _enriched_membership_bytes(entries, row_map_bytes)
    core_bytes = _enriched_core_bytes(entries, row_map_bytes, membership_bytes)
    snapshot_id = "sha256:" + _digest(core_bytes)
    store = _make_store(
        tmp_path / "store", 1, snapshot_id, core_bytes, row_map_bytes, membership_bytes
    )
    originals = source_admission.OriginalStore(tmp_path / "originals")
    derived_root = tmp_path / "derived"
    derived_root.mkdir(mode=0o700)
    os.chmod(str(derived_root), 0o700)
    derived = derived_store.Store(str(derived_root))
    row_map = raw_snapshot_rows._parse_enriched(row_map_bytes)
    membership = raw_snapshot_membership._parse_enriched(membership_bytes)
    data = raw_snapshot_files.BoundEnrichedSnapshotData(
        snapshot_id, core_bytes, row_map, membership, ()
    )
    monkeypatch.setattr(
        raw_snapshot_directory,
        "load_enriched_directory",
        _make_delegate(data, counts),
    )
    owner = raw_snapshot_pin.PinOwner()
    owner._acquire_expected_enriched_selected_data(
        originals,
        derived,
        str(store),
        snapshot_id,
        1,
        end=time.monotonic() + 30.0,
        owners=(),
        grants=GRANTS,
        restrictions=None,
        template_id="tpl-1",
        policy=None,
        runtime=None,
        policy_observation=None,
    )
    root = _make_root(tmp_path / "policy-root", 1, _payload(documents, operations))
    reader = private_policy_capture.PolicyCaptureReader(str(root))
    if required_operations is None:
        admission = private_policy_request.request_current_view(
            reader, _SUPPLIED, deadline_ms=30000
        )
    else:
        # The bounded current-view control for the exact required
        # operations: the nominal admission built without mutating any
        # of its fields.
        admission = private_policy_request._admit_current_view(
            reader, _SUPPLIED, time.monotonic() + 30000 / 1000, required_operations
        )
    return SimpleNamespace(
        owner=owner,
        originals=originals,
        derived=derived,
        reader=reader,
        admission=admission,
        root=root,
        store=store,
        snapshot_id=snapshot_id,
        core_bytes=core_bytes,
        counts=counts,
    )


def _release(scenario):
    owner = scenario.owner
    target = scenario.store / "snapshots" / scenario.snapshot_id[7:]
    try:
        owner.close()
    finally:
        # Restore the snapshot target's write bit so the disposable scratch is
        # removable by the runner; this touches only the private test store.
        try:
            os.chmod(str(target), 0o700)
        except OSError:
            pass
    scenario.originals.close()
    scenario.derived.close()


_QUESTION = "synthetic-retained-question"


def _question():
    return hashlib.sha256(_QUESTION.encode("utf-8")).hexdigest()


def _admission_of(scenario):
    return q.QueryAdmission(
        scenario.snapshot_id, _digest(scenario.core_bytes), _question(), "search"
    )


def _refused(call):
    try:
        call()
    except poqa.OnlineQueryAuthorityError:
        return True
    return False


# ------------------------------------------------------------ tests


def test_authority_origin_is_lane_worktree():
    # Derived from this test file's resolved physical location
    # (tests/integration/... -> worktree root / src), so the provider under
    # test is the lane worktree's source, not a stale or other checkout.
    src = Path(__file__).resolve().parents[2] / "src"
    assert src.is_dir()
    assert Path(poqa.__file__).resolve() == (
        src / "slaif_raggedized_helper" / "private_online_query_authority.py"
    )


def test_authority_positive_epoch_grants_unavailable(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        value = provider("b1", _admission_of(sc))
        assert type(value) is q.QueryAuthority
        assert value.epoch == sc.admission.policy_id[7:]
        assert re.fullmatch(r"[0-9a-f]{64}", value.epoch) is not None
        assert value.grants == GRANTS
        assert value.restrictions is None
        assert value.unavailable_partitions == ()
    finally:
        _release(sc)


def test_authority_absent_pair_unavailable_partition_usable(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_B_STALE)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        value = provider("b1", _admission_of(sc))
        # the exact stale pair on DOC_B drives its partition unavailable while
        # the authorized, unaffected selected partitions A and C remain usable
        assert value.unavailable_partitions == (_PART_B,)
        assert _PART_A not in value.unavailable_partitions
        assert _PART_C not in value.unavailable_partitions
        assert value.epoch == sc.admission.policy_id[7:]
        assert value.grants == GRANTS
    finally:
        _release(sc)


def test_authority_zero_row_entries_included(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_B_STALE)
    try:
        membership = sc.owner.value.data.membership
        assert all(entry.ordinals == () for entry in membership.entries)
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        value = provider("b1", _admission_of(sc))
        # the unavailable partition belongs to an admitted zero-row entry
        assert value.unavailable_partitions == (_PART_B,)
        by_partition = {entry.partition_id: entry for entry in membership.entries}
        assert by_partition[_PART_B].ordinals == ()
    finally:
        _release(sc)


def test_authority_reobserves_selection_twice_per_boundary(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        _install_counting(monkeypatch, sc)
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        assert counts["read_selection"] == 0  # preparation reobserves nothing
        provider("b1", _admission_of(sc))
        assert counts["read_selection"] == 2  # before and after the scope cut
        provider("b2", _admission_of(sc))
        assert counts["read_selection"] == 4
    finally:
        _release(sc)


def test_authority_does_no_pin_reload_close_acquire(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        _install_counting(monkeypatch, sc)
        assert counts["load_enriched_directory"] == 2  # the genuine acquisition
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        provider("b1", _admission_of(sc))
        provider("b2", _admission_of(sc))
        # the provider borrows the held capture: no reload, no full
        # owner.check revalidation, and no pin acquire or close
        assert counts["load_enriched_directory"] == 2
        assert counts["owner_check"] == 0
        assert counts["owner_close"] == 0
        assert counts["owner_acquire"] == 0
    finally:
        _release(sc)


def test_authority_explicit_empty_restrictions_distinct_from_none(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        none_provider = poqa.prepare_online_query_authority(
            sc.admission, sc.owner, question=_QUESTION
        )
        empty_provider = poqa.prepare_online_query_authority(
            sc.admission, sc.owner, question=_QUESTION, restrictions=_EMPTY_RESTRICTIONS
        )
        none_value = none_provider("b1", _admission_of(sc))
        empty_value = empty_provider("b1", _admission_of(sc))
        assert none_value.restrictions is None
        assert empty_value.restrictions is not None
        assert empty_value.restrictions == _EMPTY_RESTRICTIONS
        none_hash = raw_lexical_search._authority_hash(none_value.grants, none_value.restrictions)
        empty_hash = raw_lexical_search._authority_hash(
            empty_value.grants, empty_value.restrictions
        )
        assert none_hash != empty_hash
    finally:
        _release(sc)


def test_authority_existing_evaluation_caller_preserved(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_B_STALE)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        admission = _admission_of(sc)
        partitions = {entry.partition_id for entry in sc.owner.value.data.membership.entries}
        # The exact validation the existing retained entry applies to the
        # authority its provider returns (the entry's policy(boundary) cut):
        value = provider("eval", admission)
        assert type(value) is q.QueryAuthority and re.fullmatch(r"[0-9a-f]{64}", value.epoch)
        grants, restrictions = raw_lexical_search._authority(value.grants, value.restrictions)
        assert grants is not None
        unavailable = value.unavailable_partitions
        assert type(unavailable) is tuple and len(unavailable) <= 128
        assert all(re.fullmatch(r"sha256:[0-9a-f]{64}", item) for item in unavailable)
        assert tuple(sorted(set(unavailable))) == unavailable
        assert set(unavailable) <= partitions
        authority_hash = raw_lexical_search._authority_hash(grants, restrictions)
        assert re.fullmatch(r"[0-9a-f]{64}", authority_hash) is not None
    finally:
        _release(sc)


def test_authority_stable_across_boundaries(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        first = provider("b1", _admission_of(sc))
        second = provider("b2", _admission_of(sc))
        assert first.epoch == second.epoch
        assert first.grants == second.grants
        assert first.restrictions == second.restrictions
        assert first.unavailable_partitions == second.unavailable_partitions
        h1 = raw_lexical_search._authority_hash(first.grants, first.restrictions)
        h2 = raw_lexical_search._authority_hash(second.grants, second.restrictions)
        assert h1 == h2
    finally:
        _release(sc)


def test_refusal_snapshot_mismatch(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        bad = q.QueryAdmission("sha256:" + "9" * 64, _digest(sc.core_bytes), _question(), "search")
        assert _refused(lambda: provider("b1", bad)) is True
    finally:
        _release(sc)


def test_refusal_core_mismatch(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        bad = q.QueryAdmission(sc.snapshot_id, "0" * 64, _question(), "search")
        assert _refused(lambda: provider("b1", bad)) is True
    finally:
        _release(sc)


def test_refusal_question_malformed(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        bad = q.QueryAdmission(sc.snapshot_id, _digest(sc.core_bytes), "nothex64", "search")
        assert _refused(lambda: provider("b1", bad)) is True
    finally:
        _release(sc)


def test_refusal_operation_wrong(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        bad = q.QueryAdmission(sc.snapshot_id, _digest(sc.core_bytes), _question(), "search:other")
        assert _refused(lambda: provider("b1", bad)) is True
    finally:
        _release(sc)


def test_refusal_question_distinct_identity(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        # A distinct canonical question identity (a different valid bare
        # sha256 digest) must release no authority.
        other = hashlib.sha256((_QUESTION + " ").encode("utf-8")).hexdigest()
        bad = q.QueryAdmission(sc.snapshot_id, _digest(sc.core_bytes), other, "search")
        assert _refused(lambda: provider("b1", bad)) is True
    finally:
        _release(sc)


def _tampered_held_membership(sc, **mutation):
    # One tampered held capture: the retained in-memory membership record
    # diverges from the pure in-memory re-admission of its own canonical
    # bytes, while the capture bytes, pointer and digest stay intact.
    data = sc.owner.value.data
    tampered = dataclasses.replace(data.membership, **mutation)
    sc.owner.value = dataclasses.replace(
        sc.owner.value, data=dataclasses.replace(data, membership=tampered)
    )


def test_refusal_membership_detached(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        original_value = sc.owner.value
        first = sc.owner.value.data.membership.entries[0]
        # A detached record: an admitted-shape zero-row entry that is not
        # present in the canonical membership bytes.
        foreign = dataclasses.replace(
            first,
            revision_id="sha256:" + "9" * 63 + "d",
            extraction_id="sha256:" + "9" * 64,
            bundle_container_id="9" * 64,
            bundle_metadata_sha256="9" * 64,
            source_scope_sha256="9" * 64,
            partition_id=schema.fingerprint(
                {"schema": 1, "corpus": "corpus-detached", "version": "v1", "labels": ["label-a"]}
            ),
        )
        try:
            _tampered_held_membership(
                sc, entries=sc.owner.value.data.membership.entries + (foreign,)
            )
            assert _refused(lambda: provider("b1", _admission_of(sc))) is True
        finally:
            sc.owner.value = original_value
    finally:
        _release(sc)


def test_refusal_membership_inconsistent(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        original_value = sc.owner.value
        # An inconsistent record: the retained record's own row count
        # contradicts its canonical membership bytes (zero rows).
        try:
            _tampered_held_membership(sc, row_count=1)
            assert _refused(lambda: provider("b1", _admission_of(sc))) is True
        finally:
            sc.owner.value = original_value
    finally:
        _release(sc)


def test_refusal_source_only_admission(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(
        tmp_path,
        monkeypatch,
        counts,
        documents=PAIRS_ALL,
        operations=("sources:read",),
        required_operations=("sources:read",),
    )
    try:
        # The actually selected source-only policy and the current
        # reader's nominal admission: the principal admits no usable
        # query authority, so preparation itself refuses, without a
        # usable provider.
        assert _refused(
            lambda: poqa.prepare_online_query_authority(
                sc.admission, sc.owner, question=_QUESTION
            )
        ) is True
    finally:
        _release(sc)


def test_refusal_owner_busy_guard(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        sc.owner.guard.acquire()  # hold the owner guard from the test
        try:
            assert _refused(lambda: provider("b1", _admission_of(sc))) is True
        finally:
            sc.owner.guard.release()
    finally:
        _release(sc)


def test_refusal_owner_foreign_pid(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        sc.owner.pid = sc.owner.pid + 1  # a foreign creator PID
        try:
            assert _refused(lambda: provider("b1", _admission_of(sc))) is True
        finally:
            sc.owner.pid = os.getpid()
    finally:
        _release(sc)


def test_refusal_owner_closed(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        sc.owner.close()
        assert sc.owner.state == "CLOSED"
        assert _refused(lambda: provider("b1", _admission_of(sc))) is True
    finally:
        _release(sc)


def test_refusal_owner_tampered_value(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        original_value = sc.owner.value
        sc.owner.value = "not-a-pindata"
        try:
            assert _refused(lambda: provider("b1", _admission_of(sc))) is True
        finally:
            sc.owner.value = original_value
    finally:
        _release(sc)


def test_refusal_changed_selected_policy(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        _replace_selection(sc.root, 2, _payload(PAIRS_B_STALE))
        assert _refused(lambda: provider("b1", _admission_of(sc))) is True
        # the genuine recheck observed the changed selection and latched the
        # admission invalid; a later recheck refuses without a further read
        assert sc.admission.recheck(deadline_ms=30000) is False
    finally:
        _release(sc)


def test_refusal_late_check(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = poqa.prepare_online_query_authority(sc.admission, sc.owner, question=_QUESTION)
        # advance the one absolute request end past the present: the original
        # deadline is crossed, so the boundary re-observation is late
        object.__setattr__(sc.admission, "_end", time.monotonic() - 1.0)
        assert sc.admission.recheck(deadline_ms=30000) is False
        assert _refused(lambda: provider("b1", _admission_of(sc))) is True
    finally:
        _release(sc)


def test_refusal_prep_malformed_owner_type(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        assert _refused(lambda: poqa.prepare_online_query_authority(
            sc.admission, object(), question=_QUESTION
        )) is True
    finally:
        _release(sc)


def _witness_payload(pairs, operations=OPERATIONS):
    # The exact current policy for the real-directory witness: the real
    # granted principal (the same verifier the supplied bytes identify)
    # with the real retained document pairs.
    principals = [
        (
            PRINCIPAL_ID,
            VERIFIER,
            operations,
            GRANTS_OK.corpora,
            GRANTS_OK.versions,
            GRANTS_OK.labels,
        )
    ]
    return encode_policy(principals, sorted(pairs.items()))


def test_authority_real_directory_exact_policy_retained_query(
    dual, tmp_path, monkeypatch  # noqa: F811
):
    # One real finalized enriched directory, one exact current policy and
    # the ordinary retained query: the provider's authority is consumed by
    # the actual retained entry end-to-end, showing the unaffected
    # selection served and the affected selection refused.
    d = dual
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    encoder, identity = _session(d, tmp_path, monkeypatch)
    try:
        staged = _bound_builder(d, _rows_ids(d), identity)
        final = final_id_of(staged.core_bytes)
        published = publish(d, root, staged.core_bytes, staged.files)
        assert published.created and published.snapshot_id == final
        first = select(d, root, final)
        assert first.pointer.generation == 1
        observation = [v2.POLICY]
        owner = raw_snapshot_pin.PinOwner()
        held = _acquire(d, root, owner, final, 1, observation)
        assert owner.state == "ACTIVE"
        assert held.data == first.data
        # The exact real retained pairs the current document rules must
        # admit.
        pairs = {}
        for entry in held.data.membership.entries:
            scope = json.loads(entry.scope_bytes)
            pairs.setdefault(scope["document_id"], []).append(
                (entry.revision_id, entry.source_scope_sha256)
            )
        assert len(pairs) == 2
        assert all(len(values) == 1 for values in pairs.values())

        policy_root = _make_root(tmp_path / "policy-root", 1, _witness_payload(pairs))
        reader = private_policy_capture.PolicyCaptureReader(str(policy_root))
        admission = private_policy_request.request_current_view(
            reader, _SUPPLIED, deadline_ms=30000
        )
        seen = []
        provider = poqa.prepare_online_query_authority(admission, owner, question=TEXT)

        def witnessing(boundary, query_admission):
            seen.append(boundary)
            return provider(boundary, query_admission)

        # Unaffected selection: the exact current policy admits every real
        # retained pair and the ordinary retained query serves.
        result = q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), owner, encoder, TEXT, witnessing
        )
        assert seen == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_return",
        ]
        assert result.snapshot_id == final
        assert result.question_sha256 == hashlib.sha256(TEXT.encode("utf-8")).hexdigest()
        assert result.policy_epoch == admission.policy_id[7:]
        assert len(result.hybrid.fusion.hits) == 2
        # Affected selection: the exact current policy minus one real
        # retained pair refuses the ordinary retained query with the
        # conservative scope unavailability.
        doc0 = sorted(pairs)[0]
        stale = {
            document: [
                (revision, "0" * 64 if document == doc0 else scope_hash)
                for revision, scope_hash in pairs[document]
            ]
            for document in pairs
        }
        stale_root = _make_root(tmp_path / "policy-root-stale", 1, _witness_payload(stale))
        stale_reader = private_policy_capture.PolicyCaptureReader(str(stale_root))
        stale_admission = private_policy_request.request_current_view(
            stale_reader, _SUPPLIED, deadline_ms=30000
        )
        stale_provider = poqa.prepare_online_query_authority(
            stale_admission, owner, question=TEXT
        )
        with pytest.raises(q.ScopeUnavailableError) as raised:
            q.search_retained_enriched_data(
                d["store"], d["derived"], str(root), owner, encoder, TEXT, stale_provider
            )
        assert str(raised.value) == "query scope unavailable"
        # The refusal latches nothing: the held pin and the original
        # admission are unchanged and still serve.
        assert owner.check() == held
        result = q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), owner, encoder, TEXT, witnessing
        )
        assert result.snapshot_id == final
        assert seen == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_return",
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_return",
        ]
        # Answer-only selection: the real selected answer-only policy,
        # composed through the trusted online-operation fixed-end entry
        # with the required operations (answer, sources:read), runs the
        # actual retained query; the internal search observations show
        # the ordinary query's fixed internal search operation.
        answer_root = _make_root(
            tmp_path / "policy-root-answer",
            1,
            _witness_payload(pairs, ("answer", "sources:read")),
        )
        answer_reader = private_policy_capture.PolicyCaptureReader(str(answer_root))
        online = private_online_operation_admission._admit_online_operation_fixed_end(
            answer_reader,
            _SUPPLIED,
            end=time.monotonic() + 30000 / 1000,
            operations=("answer", "sources:read"),
        )
        answer_seen = []
        answer_provider = poqa.prepare_online_query_authority(
            online.admission, owner, question=TEXT
        )

        def answer_witnessing(boundary, query_admission):
            answer_seen.append((boundary, query_admission.operation))
            return answer_provider(boundary, query_admission)

        answer_result = q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), owner, encoder, TEXT, answer_witnessing
        )
        assert answer_result.snapshot_id == final
        assert (
            answer_result.question_sha256
            == hashlib.sha256(TEXT.encode("utf-8")).hexdigest()
        )
        assert answer_result.policy_epoch == online.admission.policy_id[7:]
        assert len(answer_result.hybrid.fusion.hits) == 2
        # The internal retained query always constructs the fixed
        # internal search operation, even under the answer-only selected
        # policy.
        assert answer_seen == [
            ("before_encode", "search"),
            ("before_encode", "search"),
            ("before_retrieval", "search"),
            ("before_return", "search"),
        ]
    finally:
        owner.close()
        encoder.close()
