"""Private trusted current evidence-authority provider evidence
(PAR-014-CURRENT-EVIDENCE-AUTHORITY-A).

Offline and fully synthetic: every root is a private disposable temporary
directory owned by the test and every byte is generated here; no real
protected path, raw supplied bytes, network route, model or service is
touched.  The policy side uses an actual PolicyCaptureReader and a genuine
fixed-end owning-route admission (the trusted online-operation fixed-end
entry for the route's exact required operations; the test-side wire
emitter is an independent re-derivation of the typed component grammar).
The pin side uses a real PinOwner enriched acquisition over governed
synthetic input: real original/derived store objects, a real private store
namespace, a real canonical enriched pointer, real lock and association
steps, and real canonical enriched core, row-map and membership bytes with
real digests.

Explicit substituted source-loading boundary (controlled lower load): the
full-dataset enriched fixture is unavailable in this environment, so the
test-local delegate replaces only
raw_snapshot_directory.load_enriched_directory during test preparation.
It returns the real BoundEnrichedSnapshotData built from the same real
bytes (real canonical enriched core, row-map and membership admission
plus the real final-core verification run by the genuine enriched
directory route); no dense or lexical partition payload is loaded, no
originals-backed rebuild runs and no directory walk happens, and the
pass-through owner declarations are ignored at this controlled lower-load
boundary.  The pin owner's acquisition, ownership, capture association and
cleanup remain real, and the provider under test performs no snapshot
reload, source access or index work, which the counting wrappers and
canaries witness directly.

The factory takes the exact existing OnlineOperationAdmission of the
genuine trusted online-operation fixed-end entry (a bare
PolicyRequestAdmission is refused at preparation, without a usable
provider), derives the route tuple exclusively from its exact required
operations, and binds the verified selected principal to the owning
route's exact required operations at preparation (the joined guarded
answer witness uses answer plus sources:read): a source-only admission
admits no usable evidence provider for a search or answer owner and
refuses at preparation, and the online-operation entry's one owned
positive observation for an uncovered principal yields the typed denial
outcome
that the factory refuses as well.  The two supported exact trusted
route tuples each bind the provider's exact permitted protected
stages: the search-plus-source route admits the excerpt seam's read
and return stages only, and the answer-plus-source route those plus
the release guard's two guarded-answer lifecycle stages, so an
unsupported tuple refuses at preparation and a disallowed stage -
even under a principal holding the answer capability - releases no
authority before any observation.  Every invoked protected stage
admits the existing held snapshot/core ExcerptAdmission and the
explicit
document/revision/scope-checksum group by binding the raw canonical scope
checksum to the exact approved membership entry, with the entry's
separate retained policy scope digest for the current document rule and
the existing reader allowance under the same current narrowed Grants
and Restrictions: a fabricated stage, a disallowed route stage, a
variant operation, a borrowed document identity, a newer revision, an
unbound checksum, a detached or
inconsistent retained membership record, a revoked pair, a missing rule
or a disallowed scope each release no authority with the fixed
input-free refusal.  One real retained evidence projection/pack/guard in
owned fixtures and a fixed synthetic policy show the actual
before-exposure and after-completion provider calls over the one-call
guarded answer, the revoked evidence and the no-late-authority
refusals, the withheld source-only comparison and the distinct
insufficient outcome, and preserve the verified original citation
semantics.  Counting wrappers delegate the real reader, owner,
acquisition and authority functions at the intended boundaries (real
bound methods are always taken from the class, so reinstalls never wrap
a prior wrapper).  Baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import json
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
    enriched_snapshot_partitions,
    private_online_evidence_authority as poea,
    private_online_operation_admission as pooa,
    private_policy_capture,
    private_policy_request as ppr,
    provenance_records as p,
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
from slaif_raggedized_helper import raw_snapshot_publication as publication  # noqa: E402
from slaif_raggedized_helper import source_evidence as se  # noqa: E402
from slaif_raggedized_helper.embedding_vectors import POLICY_ID  # noqa: E402
from slaif_raggedized_helper.provenance_records import (  # noqa: E402
    Restrictions,
    admit_record,
)

from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    make_builder,
)
from test_evidence_original_support import support_world  # noqa: E402,F401
from test_private_evidence_retained_fixture import (  # noqa: E402
    retained_proof_world,  # noqa: F401
)

# ------------------------------------------------------------- constants

_MAGIC = b"slaif-supplied-policy-view-v1\n"
_SUPPLIED = b"synthetic-supplied-" + b"a" * 24  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(_SUPPLIED).digest()
ANSWER_OPERATIONS = ("answer", "sources:read")
SEARCH_OPERATIONS = ("search", "sources:read")
SOURCE_ONLY_OPERATIONS = ("sources:read",)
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
_NARROW_RESTRICTIONS = Restrictions(schema_version=1, corpora=CORPORA)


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
# (sorted revision) order; A and B sit inside the granted corpus/version
# and are label-covered, C sits in an ungranted corpus.  Every entry is a
# zero-row retained membership entry (ordinals empty).
ENTRY_A = _entry(DOC_A, _revision(0), 0, labels=("label-a",))
ENTRY_B = _entry(DOC_B, _revision(1), 1, labels=("label-b",))
ENTRY_C = _entry(DOC_C, _revision(2), 2, corpus="corpus-x", labels=("label-c",))
_HASH_A, _HASH_B, _HASH_C = (
    _digest(_enc(e["scope"])) for e in (ENTRY_A, ENTRY_B, ENTRY_C)
)
_REV_A, _REV_B, _REV_C = (e["revision_id"] for e in (ENTRY_A, ENTRY_B, ENTRY_C))
_PART_A = ENTRY_A["partition_id"]
_PART_B = ENTRY_B["partition_id"]
_PART_C = ENTRY_C["partition_id"]

PAIRS_ALL = [
    (DOC_A, [(_REV_A, ENTRY_A["source_scope_sha256"])]),
    (DOC_B, [(_REV_B, ENTRY_B["source_scope_sha256"])]),
    (DOC_C, [(_REV_C, ENTRY_C["source_scope_sha256"])]),
]
PAIRS_B_STALE = [
    (DOC_A, [(_REV_A, ENTRY_A["source_scope_sha256"])]),
    (DOC_B, [(_REV_B, "0" * 64)]),  # same-grant document pair withdrawal
    (DOC_C, [(_REV_C, ENTRY_C["source_scope_sha256"])]),
]
PAIRS_NO_B = [
    (DOC_A, [(_REV_A, ENTRY_A["source_scope_sha256"])]),
    (DOC_C, [(_REV_C, ENTRY_C["source_scope_sha256"])]),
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


def _payload(documents, operations=ANSWER_OPERATIONS):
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
    operations=ANSWER_OPERATIONS, required_operations=ANSWER_OPERATIONS,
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
    # The genuine fixed-end owning-route entry for the trusted route's
    # exact required operations, kept intact as the original owner
    # return object through the product entry; the one owned positive
    # observation for an uncovered principal yields the typed denial
    # outcome instead of an admission.
    operation = pooa._admit_online_operation_fixed_end(
        reader, _SUPPLIED, end=time.monotonic() + 30.0, operations=required_operations
    )
    return SimpleNamespace(
        owner=owner,
        originals=originals,
        derived=derived,
        reader=reader,
        admission=operation,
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


def _key(entry):
    # The stage's explicit group: the raw canonical scope checksum of
    # the entry's exact canonical scope bytes.
    return (entry["scope"]["document_id"], entry["revision_id"], _digest(_enc(entry["scope"])))


def _admission_of(scenario):
    return se.ExcerptAdmission(scenario.snapshot_id, _digest(scenario.core_bytes))


def _refused(call):
    try:
        call()
    except poea.OnlineEvidenceAuthorityError:
        return True
    return False


def _prepare(scenario, restrictions=None):
    return poea.prepare_online_evidence_authority(
        scenario.admission,
        scenario.owner,
        restrictions=restrictions,
    )


# ------------------------------------------------------------ tests


def test_authority_origin_is_lane_worktree():
    # Derived from this test file's resolved physical location
    # (tests/integration/... -> worktree root / src), so the provider
    # under test is the lane worktree's source, not a stale or other
    # checkout.
    src = Path(__file__).resolve().parents[2] / "src"
    assert src.is_dir()
    assert Path(poea.__file__).resolve() == (
        src / "slaif_raggedized_helper" / "private_online_evidence_authority.py"
    )


def test_authority_positive_stage_identity(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        key = _key(ENTRY_A)
        value = provider("before_exposure", _admission_of(sc), key)
        assert type(value) is se.ExcerptAuthority
        assert value.grants == GRANTS
        assert value.restrictions is None
        assert (value.document_id, value.revision_id, value.scope_sha256) == key
        # The existing bounded observation, per-document admission and
        # reader allowance the normal evidence consumers apply to the
        # returned authority.
        grants, restrictions, doc, rev, scope = se._observation(value)
        assert (doc, rev, scope) == key
        scope_record = p.admit_record("Scope", _enc(ENTRY_A["scope"]))
        se._per_document(scope_record, doc, rev, scope)
        assert p.reader_allows(scope_record, grants, restrictions) is True
        assert se._authority_hash(grants, restrictions, doc, rev, scope) == (
            se._authority_hash(*se._observation(value))
        )
    finally:
        _release(sc)


def test_authority_each_protected_stage_served(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        key = _key(ENTRY_A)
        for stage in ("before_read", "before_return", "before_exposure", "after_completion"):
            value = provider(stage, _admission_of(sc), key)
            assert (value.document_id, value.revision_id, value.scope_sha256) == key
        # A fabricated, empty or non-string stage releases no authority.
        assert _refused(lambda: provider("before_write", _admission_of(sc), key)) is True
        assert _refused(lambda: provider("", _admission_of(sc), key)) is True
        assert _refused(lambda: provider(1, _admission_of(sc), key)) is True
    finally:
        _release(sc)


def test_authority_search_owner_served(tmp_path, monkeypatch):
    counts = _counts()
    # The genuine search route whose verified selected principal also
    # holds the answer capability: the route's exact tuple - not the
    # principal's broader capability - binds the permitted stages.
    sc = _build(
        tmp_path,
        monkeypatch,
        counts,
        documents=PAIRS_ALL,
        operations=("answer", "search", "sources:read"),
        required_operations=SEARCH_OPERATIONS,
    )
    try:
        _install_counting(monkeypatch, sc)
        provider = _prepare(sc)
        key = _key(ENTRY_A)
        # The search tuple permits the excerpt seam's read and return
        # stages only...
        value = provider("before_read", _admission_of(sc), key)
        assert (value.document_id, value.revision_id, value.scope_sha256) == key
        assert value.grants == GRANTS
        value = provider("before_return", _admission_of(sc), key)
        assert (value.document_id, value.revision_id, value.scope_sha256) == key
        assert value.grants == GRANTS
        assert counts["read_selection"] == 4
        # ...and the guarded-answer lifecycle stages have a fixed
        # refusal before any further observation or held work, even
        # though the principal holds the answer capability.
        assert _refused(
            lambda: provider("before_exposure", _admission_of(sc), key)
        ) is True
        assert _refused(
            lambda: provider("after_completion", _admission_of(sc), key)
        ) is True
        assert counts["read_selection"] == 4
        assert counts["owner_check"] == 0
        assert counts["owner_close"] == 0
        assert counts["owner_acquire"] == 0
    finally:
        _release(sc)


def test_authority_withdrawn_pair_refused_unaffected_served(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_B_STALE)
    try:
        provider = _prepare(sc)
        # The exact revoked pair on DOC_B releases no authority...
        assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_B)))
        # ...while the authorized, unaffected selected partition A
        # stays served (the withheld comparison; the ungranted-corpus
        # partition C refuses, as its dedicated test shows).
        value = provider("before_exposure", _admission_of(sc), _key(ENTRY_A))
        assert (value.document_id, value.revision_id, value.scope_sha256) == _key(ENTRY_A)
    finally:
        _release(sc)


def test_authority_missing_rule_refused(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_NO_B)
    try:
        provider = _prepare(sc)
        # A missing document rule makes the complete entry unavailable.
        assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_B)))
        value = provider("before_exposure", _admission_of(sc), _key(ENTRY_A))
        assert (value.document_id, value.revision_id, value.scope_sha256) == _key(ENTRY_A)
    finally:
        _release(sc)


def test_authority_ungranted_corpus_refused(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        # The admitted pair exists, but the existing reader allowance
        # under the current narrowed grants does not cover the entry's
        # corpus: no authority.
        assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_C)))
    finally:
        _release(sc)


def test_authority_reobserves_selection_twice_per_stage(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        _install_counting(monkeypatch, sc)
        provider = _prepare(sc)
        assert counts["read_selection"] == 0  # preparation reobserves nothing
        provider("before_exposure", _admission_of(sc), _key(ENTRY_A))
        assert counts["read_selection"] == 2  # before the cut, before release
        provider("after_completion", _admission_of(sc), _key(ENTRY_A))
        assert counts["read_selection"] == 4
    finally:
        _release(sc)


def test_authority_does_no_pin_reload_close_acquire(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        _install_counting(monkeypatch, sc)
        loaded = counts["load_enriched_directory"]
        provider = _prepare(sc)
        key = _key(ENTRY_A)
        provider("before_read", _admission_of(sc), key)
        provider("after_completion", _admission_of(sc), key)
        # The provider borrows the held capture: no reload, no full
        # owner.check revalidation, and no pin acquire or close.
        assert counts["load_enriched_directory"] == loaded
        assert counts["owner_check"] == 0
        assert counts["owner_close"] == 0
        assert counts["owner_acquire"] == 0
    finally:
        _release(sc)


def test_authority_restrictions_narrow_only(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        none_provider = _prepare(sc)
        narrow_provider = _prepare(sc, restrictions=_NARROW_RESTRICTIONS)
        key = _key(ENTRY_A)
        none_value = none_provider("before_exposure", _admission_of(sc), key)
        narrow_value = narrow_provider("before_exposure", _admission_of(sc), key)
        assert none_value.restrictions is None
        assert narrow_value.restrictions == _NARROW_RESTRICTIONS
        none_hash = se._authority_hash(none_value.grants, none_value.restrictions, *key)
        narrow_hash = se._authority_hash(narrow_value.grants, narrow_value.restrictions, *key)
        assert none_hash != narrow_hash
    finally:
        _release(sc)


def test_authority_explicit_empty_restrictions_refuse(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        # The explicit empty Restrictions stays distinct from None: it
        # is a valid narrowing identity that prepares, but it narrows
        # the reader allowance to nothing, so no stage releases
        # authority while the un-narrowed provider serves.
        empty_provider = _prepare(sc, restrictions=_EMPTY_RESTRICTIONS)
        none_provider = _prepare(sc)
        key = _key(ENTRY_A)
        assert _refused(
            lambda: empty_provider("before_exposure", _admission_of(sc), key)
        ) is True
        value = none_provider("before_exposure", _admission_of(sc), key)
        assert value.restrictions is None
    finally:
        _release(sc)


def test_authority_stable_across_stages(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        key = _key(ENTRY_A)
        end_before = sc.admission.admission._end
        first = provider("before_exposure", _admission_of(sc), key)
        second = provider("after_completion", _admission_of(sc), key)
        assert first.grants == second.grants
        assert first.grants is second.grants
        assert first.restrictions == second.restrictions
        assert (
            first.document_id,
            first.revision_id,
            first.scope_sha256,
        ) == (second.document_id, second.revision_id, second.scope_sha256)
        h1 = se._authority_hash(first.grants, first.restrictions, *key)
        h2 = se._authority_hash(second.grants, second.restrictions, *key)
        assert h1 == h2
        # The stable restriction value remains equal to its
        # independently normalized bound across observations (None
        # stays None), and the one absolute original end stays fixed.
        assert first.restrictions is None
        assert second.restrictions is None
        assert sc.admission.admission._end == end_before
        narrow = _prepare(sc, restrictions=_NARROW_RESTRICTIONS)
        normalized = poea._validated_restrictions(_NARROW_RESTRICTIONS)
        first_n = narrow("before_exposure", _admission_of(sc), key)
        second_n = narrow("after_completion", _admission_of(sc), key)
        assert first_n.restrictions is second_n.restrictions
        assert first_n.restrictions == normalized
        assert second_n.restrictions == normalized
        assert sc.admission.admission._end == end_before
    finally:
        _release(sc)


def test_refusal_snapshot_mismatch(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        bad = se.ExcerptAdmission("sha256:" + "9" * 64, _digest(sc.core_bytes))
        assert _refused(lambda: provider("before_exposure", bad, _key(ENTRY_A))) is True
    finally:
        _release(sc)


def test_refusal_core_mismatch(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        bad = se.ExcerptAdmission(sc.snapshot_id, "0" * 64)
        assert _refused(lambda: provider("before_exposure", bad, _key(ENTRY_A))) is True
    finally:
        _release(sc)


def test_refusal_operation_variant(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        # A variant operation (the guard's distinct operation) is not
        # the excerpt seam's fixed operation: no authority.
        bad = se.ExcerptAdmission(
            sc.snapshot_id, _digest(sc.core_bytes), operation="pack_release_guard"
        )
        assert _refused(lambda: provider("before_exposure", bad, _key(ENTRY_A))) is True
    finally:
        _release(sc)


def test_refusal_key_malformed(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        document_id, revision_id, scope_sha256 = _key(ENTRY_A)
        bad_revision = (document_id, "nothex", scope_sha256)
        assert _refused(
            lambda: provider("before_exposure", _admission_of(sc), bad_revision)
        ) is True
        bad_scope = (document_id, revision_id, "0" * 63)
        assert _refused(
            lambda: provider("before_exposure", _admission_of(sc), bad_scope)
        ) is True
        assert _refused(
            lambda: provider("before_exposure", _admission_of(sc), "not-a-tuple")
        ) is True
    finally:
        _release(sc)


def test_refusal_scope_digest_unbound(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        # A well-shaped raw canonical scope checksum that is bound to
        # no approved membership entry (a borrowed digest).
        bad = (DOC_A, _REV_A, "0" * 64)
        assert _refused(lambda: provider("before_exposure", _admission_of(sc), bad)) is True
    finally:
        _release(sc)


def test_refusal_newer_revision(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        # The exact scope checksum of ENTRY_A under a different
        # (newer) revision is bound to no approved entry: no material
        # from a newer revision enters the selected authority.
        bad = (DOC_A, _REV_B, _HASH_A)
        assert _refused(lambda: provider("before_exposure", _admission_of(sc), bad)) is True
    finally:
        _release(sc)


def test_refusal_borrowed_document(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        # The exact approved entry's checksum and revision under a
        # borrowed document identity: no authority.
        bad = (DOC_B, _REV_A, _HASH_A)
        assert _refused(lambda: provider("before_exposure", _admission_of(sc), bad)) is True
    finally:
        _release(sc)


def _tampered_held_membership(sc, **mutation):
    # One tampered held capture: the retained in-memory membership
    # record diverges from the pure in-memory re-admission of its own
    # canonical bytes, while the capture bytes, pointer and digest stay
    # intact.
    data = sc.owner.value.data
    tampered = dataclasses.replace(data.membership, **mutation)
    sc.owner.value = dataclasses.replace(
        sc.owner.value, data=dataclasses.replace(data, membership=tampered)
    )


def test_refusal_membership_detached(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        original_value = sc.owner.value
        first = sc.owner.value.data.membership.entries[0]
        # A detached record: an admitted-shape zero-row entry that is
        # not present in the canonical membership bytes.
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
            assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A)))
        finally:
            sc.owner.value = original_value
    finally:
        _release(sc)


def test_refusal_membership_inconsistent(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        original_value = sc.owner.value
        # An inconsistent record: the retained record's own row count
        # contradicts its canonical membership bytes (zero rows).
        try:
            _tampered_held_membership(sc, row_count=1)
            assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A)))
        finally:
            sc.owner.value = original_value
    finally:
        _release(sc)


def test_refusal_source_only_admission(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(
        tmp_path, monkeypatch, counts, documents=PAIRS_ALL,
        operations=SOURCE_ONLY_OPERATIONS,
    )
    try:
        # The actually selected source-only policy: the genuine
        # fixed-end owning-route entry yields the typed denial outcome
        # for the answer route...
        assert type(sc.admission) is pooa.OnlineOperationOutcome
        assert sc.admission.kind == "online-operation-denied"
        # ...and the current reader's nominal admission builds the
        # source-only admission without mutating any of its fields.
        nominal = ppr._admit_current_view(
            sc.reader, _SUPPLIED, time.monotonic() + 30.0, SOURCE_ONLY_OPERATIONS
        )
        # A source-only admission admits no usable evidence provider
        # for a search or answer owner: the bare PolicyRequestAdmission
        # is refused at preparation, without a usable provider.
        assert _refused(
            lambda: poea.prepare_online_evidence_authority(nominal, sc.owner)
        ) is True
    finally:
        _release(sc)


def test_refusal_operations_not_covered(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(
        tmp_path, monkeypatch, counts, documents=PAIRS_ALL,
        operations=SEARCH_OPERATIONS, required_operations=ANSWER_OPERATIONS,
    )
    try:
        # The verified selected principal covers search plus
        # sources:read, not the answer route: the genuine entry yields
        # the typed denial outcome, and the factory refuses it as well.
        assert type(sc.admission) is pooa.OnlineOperationOutcome
        assert sc.admission.kind == "online-operation-denied"
        # The denial outcome is not the exact owning operation return:
        # preparation refuses it as well, without a usable provider.
        assert _refused(
            lambda: poea.prepare_online_evidence_authority(sc.admission, sc.owner)
        ) is True
    finally:
        _release(sc)


def test_refusal_owner_busy_guard(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        sc.owner.guard.acquire()  # hold the owner guard from the test
        try:
            assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A)))
        finally:
            sc.owner.guard.release()
    finally:
        _release(sc)


def test_refusal_owner_foreign_pid(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        sc.owner.pid = sc.owner.pid + 1  # a foreign creator PID
        try:
            assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A)))
        finally:
            sc.owner.pid = os.getpid()
    finally:
        _release(sc)


def test_refusal_owner_closed(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        sc.owner.close()
        assert sc.owner.state == "CLOSED"
        assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A)))
    finally:
        _release(sc)


def test_refusal_owner_tampered_value(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        original_value = sc.owner.value
        sc.owner.value = "not-a-pindata"
        try:
            assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A)))
        finally:
            sc.owner.value = original_value
    finally:
        _release(sc)


def test_refusal_changed_selected_policy(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        _replace_selection(sc.root, 2, _payload(PAIRS_B_STALE))
        assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A)))
        # The genuine recheck observed the changed selection and latched
        # the admission invalid; a later recheck refuses without a
        # further read.
        assert sc.admission.admission.recheck(deadline_ms=30000) is False
    finally:
        _release(sc)


def test_refusal_late_check(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        provider = _prepare(sc)
        # Advance the one absolute request end past the present: the
        # original deadline is crossed, so the stage re-observation is
        # late and no authority is released.
        object.__setattr__(sc.admission.admission, "_end", time.monotonic() - 1.0)
        assert sc.admission.admission.recheck(deadline_ms=30000) is False
        assert _refused(lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A)))
    finally:
        _release(sc)


def test_refusal_terminal_grant_drift(tmp_path, monkeypatch):
    # The terminal grant-drift regression over the genuine answer
    # operation under the fixed original end: a bounded in-place
    # drift of the detached nominal Grants value at the stage's final
    # genuine policy observation releases no authority at the final
    # observation cut.
    (tmp_path / "control").mkdir(mode=0o700)
    control_counts = _counts()
    control = _build(
        tmp_path / "control", monkeypatch, control_counts, documents=PAIRS_ALL
    )
    drift_counts = _counts()
    sc = _build(tmp_path, monkeypatch, drift_counts, documents=PAIRS_ALL)
    try:
        # The untouched genuine answer operation under the fixed
        # original end serves the stage with the same checked grants
        # object the admission holds.
        control_provider = _prepare(control)
        control_key = _key(ENTRY_A)
        control_end = control.admission.admission._end
        control_value = control_provider(
            "before_exposure", _admission_of(control), control_key
        )
        assert control_value.grants == GRANTS
        assert control_value.grants is control.admission.admission.grants
        assert control.admission.admission._end == control_end
        # The bounded local test control: the detached nominal Grants
        # value drifts in place, still a valid bounded DTO, at the
        # stage's final genuine policy observation (the second
        # recheck read of the stage).
        reader = sc.reader
        real_read = private_policy_capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader)
        )
        drifted = False

        def drift_read(*args, **kwargs):
            nonlocal drifted
            drift_counts["read_selection"] += 1
            if drift_counts["read_selection"] == 2 and not drifted:
                drifted = True
                object.__setattr__(
                    sc.admission.admission.grants, "labels", ("label-a", "label-b")
                )
            return real_read(*args, **kwargs)

        monkeypatch.setattr(reader, "read_selection", drift_read)
        provider = _prepare(sc)
        end_before = sc.admission.admission._end
        assert _refused(
            lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A))
        )
        assert drifted
        assert drift_counts["read_selection"] == 2
        assert sc.admission.admission._end == end_before
    finally:
        _release(control)
        _release(sc)


def test_refusal_original_end_reached_future_reset(tmp_path, monkeypatch):
    # The original-end binding regression over the genuine answer
    # operation: the provider is prepared under the original finite
    # absolute end, that end is then reached while the retained
    # admission's end field is separately altered to a still-valid
    # future end; the stage observes and releases under the captured
    # original end, so the mismatched retained end refuses before
    # any work.
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        _install_counting(monkeypatch, sc)
        object.__setattr__(sc.admission.admission, "_end", time.monotonic() + 0.5)
        provider = _prepare(sc)
        time.sleep(0.7)
        # The separately altered future end is still valid, but the
        # original end is reached: the stage is refused before any
        # observation or held work.
        object.__setattr__(sc.admission.admission, "_end", time.monotonic() + 30.0)
        assert _refused(
            lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A))
        )
        assert counts["read_selection"] == 0
    finally:
        _release(sc)


def test_refusal_modified_returned_restrictions(tmp_path, monkeypatch):
    # The restrictions-anchor regression over the genuine answer
    # operation: the prepared provider serves a real narrowed stage,
    # and the previously returned restriction value is then changed
    # in place; the stable outward Restrictions must agree with the
    # independently normalized anchor, so the changed value never
    # affects later authority.  One dedicated narrowing instance
    # carries the bounded in-place drift on the detached released
    # snapshot, so the drift never touches the supplied object or
    # another witness's restriction value.
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        _install_counting(monkeypatch, sc)
        narrow = Restrictions(schema_version=1, corpora=CORPORA)
        provider = _prepare(sc, restrictions=narrow)
        key = _key(ENTRY_A)
        first = provider("before_exposure", _admission_of(sc), key)
        assert first.restrictions == narrow
        assert first.restrictions is not narrow
        # The bounded local test control: the previously returned
        # restriction value drifts in place, still a valid bounded
        # DTO, and the anchor is never placed in an ExcerptAuthority.
        object.__setattr__(first.restrictions, "corpora", ())
        assert _refused(
            lambda: provider("after_completion", _admission_of(sc), key)
        )
        # The served stage performed its two genuine rechecks; the
        # refused stage performed none.
        assert counts["read_selection"] == 2
    finally:
        _release(sc)


def test_refusal_prep_malformed_owner_type(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        assert _refused(
            lambda: poea.prepare_online_evidence_authority(
                sc.admission, object()
            )
        ) is True
    finally:
        _release(sc)


def test_refusal_prep_malformed_admission_type(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        assert _refused(
            lambda: poea.prepare_online_evidence_authority(
                object(), sc.owner
            )
        ) is True
    finally:
        _release(sc)


def test_refusal_prep_standalone_source_operations(tmp_path, monkeypatch):
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        _install_counting(monkeypatch, sc)
        # The standalone source-read tuple belongs to the separate
        # source-read gate: the route binding derived from it refuses
        # at preparation before any observation, without a usable
        # provider.
        source_operation = pooa.OnlineOperationAdmission(
            sc.admission.admission, SOURCE_ONLY_OPERATIONS
        )
        assert _refused(
            lambda: poea.prepare_online_evidence_authority(
                source_operation, sc.owner
            )
        ) is True
        assert counts["read_selection"] == 0
        # An admitted but unsupported route tuple - not one of the two
        # supported exact trusted route tuples - refuses as well,
        # before any observation.
        unsupported_operation = pooa.OnlineOperationAdmission(
            sc.admission.admission, ("answer",)
        )
        assert _refused(
            lambda: poea.prepare_online_evidence_authority(
                unsupported_operation, sc.owner
            )
        ) is True
        assert counts["read_selection"] == 0
    finally:
        _release(sc)


def test_refusal_prep_changed_supplied_restrictions(tmp_path, monkeypatch):
    # The existing provider-only entry keeps its detached normalized
    # narrowing: after preparation, changing only the original
    # supplied Restrictions object never changes the provider's
    # outward narrowing or its independently normalized anchor, so
    # the stage still serves and releases the detached snapshot, not
    # the changed input.
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        _install_counting(monkeypatch, sc)
        narrowing = Restrictions(schema_version=1, corpora=CORPORA)
        provider = _prepare(sc, restrictions=narrowing)
        object.__setattr__(narrowing, "corpora", ())
        value = provider("before_exposure", _admission_of(sc), _key(ENTRY_A))
        assert value.restrictions is not narrowing
        assert value.restrictions.corpora == CORPORA
        # The served stage performed its two genuine rechecks.
        assert counts["read_selection"] == 2
    finally:
        _release(sc)


def test_provider_only_entry_shape_and_restricted_handoff(tmp_path, monkeypatch):
    # The existing provider-only entry keeps its exact call shape and
    # returns only the callable: it accepts no caller-supplied output
    # slot, so the bounded nominal SEARCH fixture receives no
    # captured scope references through it - the checked references
    # hand off through the answer-only entry only, after its route
    # and end checks.
    assert list(inspect.signature(
        poea.prepare_online_evidence_authority
    ).parameters) == ["operation", "owner", "restrictions"]
    counts = _counts()
    sc = _build(
        tmp_path,
        monkeypatch,
        counts,
        documents=PAIRS_ALL,
        operations=("answer", "search", "sources:read"),
        required_operations=SEARCH_OPERATIONS,
    )
    try:
        with pytest.raises(TypeError):
            poea.prepare_online_evidence_authority(
                sc.admission, sc.owner, bound=object()
            )
        provider = poea.prepare_online_evidence_authority(
            sc.admission, sc.owner
        )
        assert callable(provider)
        value = provider("before_read", _admission_of(sc), _key(ENTRY_A))
        assert type(value) is se.ExcerptAuthority
        # The search fixture gains no answer-route reference or
        # stage through the provider-only entry: the guarded-answer
        # lifecycle stage still refuses.
        assert _refused(
            lambda: provider("before_exposure", _admission_of(sc), _key(ENTRY_A))
        ) is True
    finally:
        _release(sc)


def test_scope_exposes_provider_bound_grants(tmp_path, monkeypatch):
    # The prepared view comes from the same validation that captures
    # the provider: an equal-but-distinct Grants value substituted on
    # the admission record after the shared bounded preparation is
    # exposed by no part of the scope - the view carries the grants
    # reference the preparation actually bound, not the record's
    # later value.
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    record = sc.admission.admission
    owned = record.grants
    duplicate = owned.model_copy()
    prepare = poea._prepare_bound_authority

    def change_after_preparation(*args, **kwargs):
        prepared = prepare(*args, **kwargs)
        object.__setattr__(record, "grants", duplicate)
        return prepared

    try:
        monkeypatch.setattr(
            poea, "prepare_online_evidence_authority", change_after_preparation
        )
        scope = poea._prepare_answer_support_scope(sc.admission, sc.owner)
        observed = scope.provider("before_exposure", _admission_of(sc), _key(ENTRY_A))
        assert scope.grants is observed.grants
        assert scope.grants is owned
    finally:
        _release(sc)


def test_scope_refuses_expiry_after_staging(tmp_path, monkeypatch):
    # The bounded clock reaches the original end as the prepared view
    # is staged: the preparation checks the same finite original end
    # again after staging and before the scope is returned, so the
    # staged view is refused rather than returned usable.
    counts = _counts()
    sc = _build(tmp_path, monkeypatch, counts, documents=PAIRS_ALL)
    try:
        cls = poea._AnswerSupportScope
        real_init = cls.__init__
        staged = []
        actual_clock = time.monotonic

        def observed_init(self, *args, **kwargs):
            real_init(self, *args, **kwargs)
            staged.append(self.end)

        def observed_end(end):
            now = staged[0] if staged else actual_clock()
            if now >= end:
                raise poea._Refused()

        monkeypatch.setattr(cls, "__init__", observed_init)
        monkeypatch.setattr(poea, "_still_within", observed_end)
        assert _refused(
            lambda: poea._prepare_answer_support_scope(sc.admission, sc.owner)
        ) is True
    finally:
        _release(sc)


# ------------------------------------------------- real retained witness


def _witness_pairs(held):
    # The exact real retained pairs the current document rules must
    # admit, from the checked canonical held membership bytes: the
    # retained chunks of one document carry that document's single
    # retained pair, and the document rules require unique ascending
    # pairs.
    pairs = {}
    for entry in held.data.membership.entries:
        scope = json.loads(entry.scope_bytes)
        pairs.setdefault(scope["document_id"], set()).add(
            (entry.revision_id, entry.source_scope_sha256)
        )
    return {document: sorted(pair_set) for document, pair_set in pairs.items()}


def _witness_payload(pairs, operations=ANSWER_OPERATIONS):
    # The fixed synthetic policy for the real retained witness: the
    # real granted principal (the same verifier the supplied bytes
    # identify) with the real retained document pairs, and the grants
    # the existing answer witness serves (GRANTS_OK).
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


def _witness_admission(
    tmp_path, name, payload, operations=ANSWER_OPERATIONS, generation=1, end=None,
):
    policy_root = _make_root(tmp_path / name, generation, payload)
    reader = private_policy_capture.PolicyCaptureReader(str(policy_root))
    operation = pooa._admit_online_operation_fixed_end(
        reader,
        _SUPPLIED,
        end=end if end is not None else time.monotonic() + 30.0,
        operations=operations,
    )
    assert type(operation) is pooa.OnlineOperationAdmission
    # The original owner return object, kept intact through the
    # product entry.
    return policy_root, reader, operation


def _character_count(sequence):
    """The trusted count operation: the strict UTF-8 character count of
    the complete exact ordered candidate evidence sequence."""
    return sum(len(text) for group in sequence for text in group)


def _blocks_by_id(f):
    d = f["world"]
    deadline_ms = int((f["end"] - time.monotonic()) * 1000)
    from slaif_raggedized_helper import raw_snapshot_catalog as catalog

    loaded = catalog.load_retained_enriched_catalog(
        f["owner"], d["store"], d["derived"], str(f["root"]),
        deadline_ms=deadline_ms,
    )
    blocks_by_id = {}
    for raw_block in loaded.blocks:
        block = p.admit_record("Block", raw_block)
        blocks_by_id.setdefault(block.block_id, block)
    return blocks_by_id


def _key_x(f):
    row = f["rows"]["b0"]
    return (row["document_id"], row["revision_id"], row["scope_sha256"])


def _unit_intervals(f):
    d = f["world"]
    return {
        d["ml_block"].block_id: [(f["warning"].start, f["warning"].end)],
        d["alpha_block"].block_id: [(d["alpha_start"], d["alpha_end"])],
    }


def _covered_by_unit(f, block_id, start, stop):
    for unit_start, unit_end in _unit_intervals(f).get(block_id, ()):
        if unit_start <= start and stop <= unit_end:
            return True
        if unit_start < stop and start < unit_end:
            return "partial"
    return False


def _b0_spans(f):
    blocks = _blocks_by_id(f)
    chunk = f["world"]["chunk_b0"]
    fragments = [part for part in chunk.fragments if type(part) is p.SourceFragment]
    assert all(
        blocks[part.block_id].revision_id == chunk.revision_id for part in fragments
    )
    return tuple(
        (part.block_id, part.start, part.end)
        for part in fragments
        if blocks[part.block_id].origin == "native" and blocks[part.block_id].kind != "visual"
    )


def _expected_ordered(f):
    d = f["world"]
    b0_spans = _b0_spans(f)
    states = [_covered_by_unit(f, b, s, e) for (b, s, e) in b0_spans]
    assert all(state is False or state is True for state in states)
    expected = [
        (d["ml_block"].block_id, f["warning"].start, f["warning"].end, d["chunk_b0"].chunk_id)
    ]
    expected += [
        (d["alpha_block"].block_id, fragment.start, fragment.end, d["chunk_b3"].chunk_id)
        for fragment in d["b3_alpha_frags"]
    ]
    expected += [
        (b, s, e, d["chunk_b0"].chunk_id)
        for (b, s, e), state in zip(b0_spans, states)
        if not state
    ]
    return b0_spans, expected


def _support_kwargs(f):
    from test_parent_request_seam_composition import TEMPLATE_ID
    import test_contextualization_owned_reuse as v2

    return dict(
        support_plan=f["plan"],
        annotation_owner=f["annotation_owner"],
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        warning=f["warning"],
    )


def test_authority_real_retained_projection_pack_guard(
    retained_proof_world, tmp_path, monkeypatch, server  # noqa: F811
):
    # One real retained evidence projection/pack/guard in owned fixtures
    # and a fixed synthetic policy: the one-call guarded answer is
    # served through the trusted provider with the actual
    # before-exposure and after-completion provider calls, the revoked
    # evidence and the no-late-authority refusals release nothing, the
    # withheld source-only comparison admits no usable provider, the
    # distinct insufficient outcome passes through, and the verified
    # original citation semantics are preserved.
    import test_contextualization_owned_reuse as v2
    from test_private_citation_source import (
        SUPPLIED as CITED_SUPPLIED,
        _install_policy_world,
        _policy_scope_digest,
    )
    from test_private_evidence_answer import (
        QUESTION,
        HISTORY,
        MODEL,
        RESERVE,
        RESPONSES_PATH,
        DEADLINE,
        _guarded_generator,
        count_units,
        expected_payload,
        gateway_backend_fingerprint,
        loopback_scenario,
        make_config,
        make_observe,
    )
    from slaif_raggedized_helper import (
        private_citation_source as source,
    )
    from slaif_raggedized_helper import (
        private_evidence_answer as normal,
    )
    from slaif_raggedized_helper import (
        private_evidence_generation as generation,
    )
    from slaif_raggedized_helper import (
        private_evidence_pack as packs,
    )
    from slaif_raggedized_helper.schema import (
        GeneratorPurpose,
        GeneratorRequest,
        ModelIdentity,
        TextItem,
    )

    fixture = retained_proof_world
    world = fixture["world"]
    key = _key_x(fixture)
    held = fixture["held"]
    scope_b = world["scope_b"]
    # The fixed synthetic policy's grants cover the fixture's real
    # retained scopes.
    assert scope_b.corpus in GRANTS_OK.corpora
    assert scope_b.version in GRANTS_OK.versions
    assert set(scope_b.labels) <= set(GRANTS_OK.labels)

    pairs = _witness_pairs(held)
    payload = _witness_payload(pairs)
    policy_root, reader, operation = _witness_admission(
        tmp_path, "policy-root", payload, end=fixture["end"]
    )
    provider = poea.prepare_online_evidence_authority(operation, fixture["owner"])
    # The scoped annotation owner: the fixture's same verified owner
    # declaration rebuilt around a builder that holds the actual
    # admitted Grants object of the witness admission and the same
    # (absent) restrictions object the trusted provider releases - the
    # contextual builder's fixed object-identity guard against the
    # first current evidence observation is kept unchanged, and the
    # admission keeps its genuine detached nominal authority value.
    base_owner = fixture["annotation_owner"]
    scoped_annotation_owner = enriched_snapshot_partitions.OwnerDeclaration(
        base_owner.chunk_id,
        base_owner.journal_root,
        base_owner.plan_bytes,
        make_builder(
            base_owner.builder._registry,
            grants=operation.admission.grants,
            restrictions=None,
            model=v2.MODEL_ROUTE,
        ),
    )
    # The revoked evidence: the exact current policy minus the real
    # retained pair of the selected document.
    doc0 = key[0]
    revoked_pairs = {
        document: [
            (revision, "0" * 64 if document == doc0 else scope_hash)
            for revision, scope_hash in pairs[document]
        ]
        for document in pairs
    }
    _, _revoked_reader, revoked_operation = _witness_admission(
        tmp_path, "policy-root-revoked", _witness_payload(revoked_pairs),
        end=fixture["end"],
    )
    revoked_provider = poea.prepare_online_evidence_authority(
        revoked_operation, fixture["owner"]
    )
    # The no-late-authority control: a fresh owning-route admission,
    # prepared under its live end, whose one absolute request end is
    # crossed after preparation.
    _, _late_reader, late_operation = _witness_admission(
        tmp_path, "policy-root-late", payload, end=fixture["end"]
    )
    late_provider = poea.prepare_online_evidence_authority(
        late_operation, fixture["owner"]
    )
    object.__setattr__(late_operation.admission, "_end", time.monotonic() - 1.0)

    # The withheld source-only comparison: the actually selected
    # source-only policy over the same real retained pairs; the bare
    # PolicyRequestAdmission is refused at preparation, without a
    # usable provider.
    source_only_payload = _witness_payload(pairs, SOURCE_ONLY_OPERATIONS)
    source_only_root = _make_root(tmp_path / "policy-root-source", 1, source_only_payload)
    source_only_reader = private_policy_capture.PolicyCaptureReader(str(source_only_root))
    source_only_admission = ppr._admit_current_view(
        source_only_reader, _SUPPLIED, fixture["end"], SOURCE_ONLY_OPERATIONS
    )
    assert _refused(
        lambda: poea.prepare_online_evidence_authority(
            source_only_admission,
            fixture["owner"],
        )
    ) is True

    observations = []

    def authorize(boundary, adm, identity, target=provider):
        observations.append((boundary, identity))
        return target(boundary, adm, identity)

    def authorize_revoke_after(boundary, adm, identity):
        observations.append((boundary, identity))
        if boundary == "after_completion":
            return revoked_provider(boundary, adm, identity)
        return provider(boundary, adm, identity)

    def authorize_revoke(boundary, adm, identity):
        observations.append((boundary, identity))
        return revoked_provider(boundary, adm, identity)

    def authorize_late(boundary, adm, identity):
        observations.append((boundary, identity))
        return late_provider(boundary, adm, identity)

    request_id = "request-014-current-evidence-authority"
    _, expected_spans = _expected_ordered(fixture)
    native_blocks = _blocks_by_id(fixture)
    expected_parts = [
        native_blocks[b].text[start:end] for b, start, end, _ in expected_spans
    ]
    items = [TextItem(text=QUESTION)]
    items.extend(TextItem(text=f"[history:{role}] {text}") for role, text in HISTORY)
    version = world["scope_b"].version
    rendered = "\n".join(
        f"[E{index}] version {json.dumps(version, ensure_ascii=True)} {text}"
        for index, text in enumerate(expected_parts, 1)
    )
    items.append(TextItem(text="Evidence:\n" + rendered))
    expected_request = GeneratorRequest(
        request_id=request_id,
        purpose=GeneratorPurpose.ANSWER,
        items=items,
        model=ModelIdentity(name=MODEL),
        max_output_tokens=RESERVE,
        deadline_seconds=DEADLINE,
        # The fixed non-empty HISTORY of this fixture selects the
        # admitted follow-up trusted instruction bytes.
        instructions=generation.EVIDENCE_INSTRUCTIONS_FOLLOWUP,
    )
    response = json.dumps(
        dict(status="answered", answer="synthetic answer", citations=["E1"])
    )
    support_kwargs = _support_kwargs(fixture)
    support_kwargs["annotation_owner"] = scoped_annotation_owner

    def invoke(authorizer, budget):
        peer = loopback_scenario(server, answer_text=response)
        config = make_config(peer.url)
        exact_payload = expected_payload(expected_request, config)
        capacity = count_units(exact_payload) + RESERVE
        observe, attempts, counts = make_observe(
            capacity, gateway_backend_fingerprint(config.route)
        )
        generator = _guarded_generator(config, observe=observe, capacity=capacity)
        result = normal.compose_normal_evidence_answer(
            fixture["result"],
            world["store"],
            world["derived"],
            str(fixture["root"]),
            fixture["owner"],
            authorizer,
            count=1,
            end=fixture["end"],
            request_id=request_id,
            budget=budget,
            count_sequence=_character_count,
            question=QUESTION,
            history=HISTORY,
            generator=generator,
            output_reserve=RESERVE,
            deadline_seconds=DEADLINE,
            **support_kwargs,
        )
        return result, peer, exact_payload, attempts

    source_budget = sum(len(part) for part in expected_parts)

    # The revoked evidence: the current policy minus the real
    # retained pair of the selected document releases no authority
    # at the first invoked stage: the real owner refuses the pack,
    # no guard stage runs, no generation starts, zero POSTs.
    observations.clear()
    result, peer, exact_payload, attempts = invoke(authorize_revoke, source_budget)
    assert type(result) is packs.NormalEvidenceRefused
    assert result.reason == packs.REASON_RELEASE
    assert peer.count(RESPONSES_PATH) == 0
    assert attempts == []
    assert observations == [("before_read", key)]

    # The no-late-authority refusal: the crossed original request
    # end releases nothing at the first invoked stage after
    # preparation: the real owner refuses the pack, no guard stage
    # runs, no generation starts, zero POSTs.
    observations.clear()
    result, peer, exact_payload, attempts = invoke(authorize_late, source_budget)
    assert type(result) is packs.NormalEvidenceRefused
    assert result.reason == packs.REASON_RELEASE
    assert peer.count(RESPONSES_PATH) == 0
    assert attempts == []
    assert observations == [("before_read", key)]

    # The distinct insufficient outcome: one under the required source
    # count yields insufficient evidence with zero gateway calls.
    result, peer, exact_payload, attempts = invoke(authorize, source_budget - 1)
    assert type(result) is packs.NormalEvidenceInsufficient
    assert result.reason == packs.INSUFF_EVIDENCE
    assert peer.count(RESPONSES_PATH) == 0
    assert attempts == []

    # The one-call guarded answer served through the trusted provider:
    # the actual before-exposure and after-completion provider calls
    # over the real retained projection, pack and guard.
    observations.clear()
    result, peer, exact_payload, attempts = invoke(authorize, source_budget)
    assert type(result) is normal.NormalEvidenceAnswer
    answer, pack = result.answer, result.pack
    assert type(answer) is generation.EvidenceAnswer
    assert answer.citations[0].evidence is pack.excerpts[0]
    assert peer.count(RESPONSES_PATH) == 1
    assert peer.requests[0].body == exact_payload
    assert len(attempts) == 1
    assert [stage for stage, _identity in observations[-2:]] == [
        "before_exposure",
        "after_completion",
    ]
    assert all(identity == key for _stage, identity in observations)
    assert "before_read" in [stage for stage, _identity in observations]
    assert "before_return" in [stage for stage, _identity in observations]

    # The revoked evidence at after_completion: a successful peer
    # response followed by a fresh refusal at the after-completion guard
    # releases neither answer nor citations, with one POST.
    # This independent case binds its own fresh genuine admission and
    # its own original bounded end - the same fixture's pattern for
    # the later narrowed operation - so its pack preparation does not
    # cross the shared original end of the earlier distinct requests;
    # its annotation owner is rebuilt around the fresh scope's exact
    # stable checked Grants, so the contextual builder's fixed
    # object-identity gate keeps the same checked reference.
    after_end = time.monotonic() + 30.0

    def invoke_after(authorizer, budget, support, *, peer):
        config = make_config(peer.url)
        exact_payload = expected_payload(expected_request, config)
        capacity = count_units(exact_payload) + RESERVE
        observe, attempts, counts = make_observe(
            capacity, gateway_backend_fingerprint(config.route)
        )
        generator = _guarded_generator(config, observe=observe, capacity=capacity)
        result = normal.compose_normal_evidence_answer(
            fixture["result"],
            world["store"],
            world["derived"],
            str(fixture["root"]),
            fixture["owner"],
            authorizer,
            count=1,
            end=after_end,
            request_id=request_id,
            budget=budget,
            count_sequence=_character_count,
            question=QUESTION,
            history=HISTORY,
            generator=generator,
            output_reserve=RESERVE,
            deadline_seconds=DEADLINE,
            **support,
        )
        return result, peer, exact_payload, attempts

    _after_root, _after_reader, after_operation = _witness_admission(
        tmp_path, "policy-root-after-completion", payload, end=after_end,
    )
    after_scope = poea._prepare_answer_support_scope(
        after_operation, fixture["owner"]
    )
    assert after_scope.grants is after_operation.admission.grants
    assert after_scope.owner is fixture["owner"]
    assert after_scope.end == after_end
    scoped_after_owner = enriched_snapshot_partitions.OwnerDeclaration(
        base_owner.chunk_id,
        base_owner.journal_root,
        base_owner.plan_bytes,
        make_builder(
            base_owner.builder._registry,
            grants=after_scope.grants,
            restrictions=after_scope.restrictions,
            model=v2.MODEL_ROUTE,
        ),
    )
    assert scoped_after_owner.builder._grants is after_scope.grants
    assert scoped_after_owner.builder._restrictions is after_scope.restrictions
    after_support_kwargs = dict(support_kwargs)
    after_support_kwargs["annotation_owner"] = scoped_after_owner
    _after_revoked_root, _after_revoked_reader, after_revoked_operation = (
        _witness_admission(
            tmp_path, "policy-root-after-completion-revoked",
            _witness_payload(revoked_pairs), end=after_end,
        )
    )
    after_revoked_provider = poea.prepare_online_evidence_authority(
        after_revoked_operation, fixture["owner"]
    )

    def authorize_revoke_after_ac(boundary, adm, identity):
        observations.append((boundary, identity))
        if boundary == "after_completion":
            return after_revoked_provider(boundary, adm, identity)
        return after_scope.provider(boundary, adm, identity)

    observations.clear()
    after_peer = loopback_scenario(server, answer_text=response)
    with pytest.raises(generation.EvidenceGenerationRefused) as exc:
        invoke_after(
            authorize_revoke_after_ac, source_budget, after_support_kwargs, peer=after_peer
        )
    assert exc.value.reason == "release"
    assert [stage for stage, _identity in observations[-1:]] == ["after_completion"]
    assert observations[-2:] == [("before_exposure", key), ("after_completion", key)]
    assert after_peer.count(RESPONSES_PATH) == 1
    assert after_peer.paths == [RESPONSES_PATH]
    assert time.monotonic() < after_end

    # -------------------------------------------------------------
    # The prepared answer support scope: the bounded private
    # preparation for the admitted answer route, binding the existing
    # stage provider, the one stable checked Grants and the exact
    # normalized Restrictions to the one real held owner and original
    # end.  The nonempty narrowing's permitted contextual support and
    # original citation resolve through the genuine COMPLETE owner
    # and one guarded synthetic loopback generation exchange; the
    # exact object sharing is proven through the verified builder's
    # fixed composition boundary, widening is disabled, and the
    # policy withdrawal and expiry refusals are unchanged.
    # The nonempty narrowing: it admits exactly the retained
    # fixture's selected document corpus, so the permitted
    # contextual support and the original citation resolve
    # under the narrowed authority while every other corpus
    # stays refused.
    narrow_restrictions = Restrictions(schema_version=1, corpora=("ctx",))
    # The scoped phases run after the fixture's one shared
    # absolute end window: a fresh owning-route admission
    # carries their own live finite end, and every scoped
    # observation and guarded exchange runs under that end.
    narrow_end = time.monotonic() + 30.0

    def invoke_narrow(authorizer, budget):
        peer = loopback_scenario(server, answer_text=response)
        config = make_config(peer.url)
        exact_payload = expected_payload(expected_request, config)
        capacity = count_units(exact_payload) + RESERVE
        observe, attempts, counts = make_observe(
            capacity, gateway_backend_fingerprint(config.route)
        )
        generator = _guarded_generator(config, observe=observe, capacity=capacity)
        result = normal.compose_normal_evidence_answer(
            fixture["result"],
            world["store"],
            world["derived"],
            str(fixture["root"]),
            fixture["owner"],
            authorizer,
            count=1,
            end=narrow_end,
            request_id=request_id,
            budget=budget,
            count_sequence=_character_count,
            question=QUESTION,
            history=HISTORY,
            generator=generator,
            output_reserve=RESERVE,
            deadline_seconds=DEADLINE,
            **support_kwargs,
        )
        return result, peer, exact_payload, attempts

    _narrow_root, _narrow_reader, narrow_operation = _witness_admission(
        tmp_path, "policy-root-narrowed", payload, end=narrow_end,
    )
    scope = poea._prepare_answer_support_scope(
        narrow_operation, fixture["owner"], restrictions=narrow_restrictions
    )
    # The exact object sharing: the scope exposes the stable checked
    # Grants the admission holds and the exact normalized
    # Restrictions snapshot the provider releases - the captured
    # reference of the same preparation, detached from the supplied
    # object - over the one real held owner and original end.
    assert scope.grants is narrow_operation.admission.grants
    assert scope.restrictions == narrow_restrictions
    assert scope.restrictions is not narrow_restrictions
    assert scope.owner is fixture["owner"]
    assert scope.end == narrow_end
    # The search tuple refuses at the new entry, without a usable
    # scope, before any observation or held work, and a bare
    # PolicyRequestAdmission refuses as well.
    search_operation = pooa.OnlineOperationAdmission(
        narrow_operation.admission, SEARCH_OPERATIONS
    )
    assert _refused(
        lambda: poea._prepare_answer_support_scope(
            search_operation,
            fixture["owner"],
            restrictions=narrow_restrictions,
        )
    ) is True
    assert _refused(
        lambda: poea._prepare_answer_support_scope(
            narrow_operation.admission, fixture["owner"]
        )
    ) is True
    # The scoped annotation owner: the fixture's same verified owner
    # declaration rebuilt around a builder that consumes the scope's
    # exact stable references - the contextual builder's fixed
    # object-identity guard against the first current evidence
    # observation is kept unchanged.
    scoped_narrow_owner = enriched_snapshot_partitions.OwnerDeclaration(
        base_owner.chunk_id,
        base_owner.journal_root,
        base_owner.plan_bytes,
        make_builder(
            base_owner.builder._registry,
            grants=scope.grants,
            restrictions=scope.restrictions,
            model=v2.MODEL_ROUTE,
        ),
    )
    assert scoped_narrow_owner.builder._grants is scope.grants
    assert scoped_narrow_owner.builder._restrictions is scope.restrictions
    support_kwargs["annotation_owner"] = scoped_narrow_owner

    def authorize_narrow(boundary, adm, identity):
        observations.append((boundary, identity))
        return scope.provider(boundary, adm, identity)

    # Disabled widening: the builder configured with the absent
    # (broader) restrictions cannot consume the released narrowing -
    # the composition boundary's exact object guard refuses after the
    # two current before-read observations, the pack reports the
    # bounded support refusal, no guard stage runs, no generation
    # starts, zero POSTs.
    widened_owner = enriched_snapshot_partitions.OwnerDeclaration(
        base_owner.chunk_id,
        base_owner.journal_root,
        base_owner.plan_bytes,
        make_builder(
            base_owner.builder._registry,
            grants=scope.grants,
            restrictions=None,
            model=v2.MODEL_ROUTE,
        ),
    )
    support_kwargs["annotation_owner"] = widened_owner
    observations.clear()
    result, peer, exact_payload, attempts = invoke_narrow(authorize_narrow, source_budget)
    assert type(result) is packs.NormalEvidenceSupportUnknown
    assert peer.count(RESPONSES_PATH) == 0
    assert attempts == []
    assert all(identity == key for _stage, identity in observations)
    assert observations[-2:] == [("before_read", key), ("before_read", key)]
    assert "before_exposure" not in [stage for stage, _ in observations]
    assert "after_completion" not in [stage for stage, _ in observations]
    # The one guarded synthetic loopback generation exchange over the
    # exact object sharing: the verified builder's fixed identity
    # guard passes because its Grants and Restrictions are the exact
    # objects the provider releases, and the permitted contextual
    # support and original citation resolve through the genuine
    # COMPLETE owner.
    support_kwargs["annotation_owner"] = scoped_narrow_owner
    observations.clear()
    result, peer, exact_payload, attempts = invoke_narrow(authorize_narrow, source_budget)
    assert type(result) is normal.NormalEvidenceAnswer
    answer_narrow, pack_narrow = result.answer, result.pack
    assert type(answer_narrow) is generation.EvidenceAnswer
    assert answer_narrow.citations[0].evidence is pack_narrow.excerpts[0]
    assert peer.count(RESPONSES_PATH) == 1
    assert peer.requests[0].body == exact_payload
    assert len(attempts) == 1
    assert [stage for stage, _identity in observations[-2:]] == [
        "before_exposure",
        "after_completion",
    ]
    assert all(identity == key for _stage, identity in observations)
    assert "before_read" in [stage for stage, _identity in observations]
    assert "before_return" in [stage for stage, _identity in observations]
    # Unchanged rejection after policy withdrawal: the narrowed scope
    # prepared over the current policy minus the real retained pair of
    # the selected document releases no authority at the first
    # invoked stage: the real owner refuses the pack, no guard stage
    # runs, no generation starts, zero POSTs.
    narrow_revoked = Restrictions(schema_version=1, corpora=("ctx",))
    _nr_root, _nr_reader, narrow_revoked_operation = _witness_admission(
        tmp_path, "policy-root-narrowed-revoked", _witness_payload(revoked_pairs),
        end=narrow_end,
    )
    narrow_revoked_scope = poea._prepare_answer_support_scope(
        narrow_revoked_operation, fixture["owner"],
        restrictions=narrow_revoked,
    )

    def authorize_narrow_revoke(boundary, adm, identity):
        observations.append((boundary, identity))
        return narrow_revoked_scope.provider(boundary, adm, identity)

    observations.clear()
    result, peer, exact_payload, attempts = invoke_narrow(
        authorize_narrow_revoke, source_budget
    )
    assert type(result) is packs.NormalEvidenceRefused
    assert result.reason == packs.REASON_RELEASE
    assert peer.count(RESPONSES_PATH) == 0
    assert attempts == []
    assert observations == [("before_read", key)]
    # Unchanged rejection after expiry: a fresh owning-route
    # admission prepared under its live end, whose one absolute
    # request end is crossed after preparation, releases nothing at
    # the first invoked stage.
    narrow_late = Restrictions(schema_version=1, corpora=("ctx",))
    _nl_root, _nl_reader, narrow_late_operation = _witness_admission(
        tmp_path, "policy-root-narrowed-late", payload, end=narrow_end,
    )
    narrow_late_scope = poea._prepare_answer_support_scope(
        narrow_late_operation, fixture["owner"], restrictions=narrow_late,
    )
    object.__setattr__(
        narrow_late_operation.admission, "_end", time.monotonic() - 1.0
    )

    def authorize_narrow_late(boundary, adm, identity):
        observations.append((boundary, identity))
        return narrow_late_scope.provider(boundary, adm, identity)

    observations.clear()
    result, peer, exact_payload, attempts = invoke_narrow(
        authorize_narrow_late, source_budget
    )
    assert type(result) is packs.NormalEvidenceRefused
    assert result.reason == packs.REASON_RELEASE
    assert peer.count(RESPONSES_PATH) == 0
    assert attempts == []
    assert observations == [("before_read", key)]
    # The original citation of the narrowed answer resolves through
    # the same server-owned registry association for the exact
    # authorized request/pack and short ID.
    narrow_old_scope = world["scope_b"]
    assert narrow_old_scope.document_id == world["scope_t"].document_id
    assert narrow_old_scope.revision_id != world["scope_t"].revision_id

    def open_warning_narrow(cscope, scope_patch, name):
        documents = [
            (
                cscope.document_id,
                [(cscope.revision_id, _policy_scope_digest(cscope))],
            )
        ]
        _, _, reader, counts = _install_policy_world(
            tmp_path, scope_patch, name, versions=(cscope.version,),
            documents=documents,
        )
        return counts, lambda: source.open_answer_citation_source(
            answer_narrow,
            pack_narrow,
            request_id,
            "E1",
            world["store"],
            world["derived"],
            str(fixture["root"]),
            fixture["owner"],
            reader,
            CITED_SUPPLIED,
            end=time.monotonic() + 20.0,
        )

    with monkeypatch.context() as allowed_narrow_patch:
        counts, action = open_warning_narrow(
            narrow_old_scope, allowed_narrow_patch, "reader-allowed-narrow"
        )
        record = action()
        assert record.span_bytes == fixture["oracle"]["warning_bytes"]
        assert (record.snapshot_id, record.revision_id, record.block_id) == (
            fixture["final"],
            narrow_old_scope.revision_id,
            world["ml_block"].block_id,
        )
        assert (record.start, record.end) == (
            fixture["warning"].start,
            fixture["warning"].end,
        )
        assert counts["match_operations"] == [("sources:read",)]


    # The verified original citation semantics: the later cited-original
    # reopen entry resolves the same server-owned registry association
    # for the exact authorized request/pack and short ID.
    old_scope, changed_scope = world["scope_b"], world["scope_t"]
    assert old_scope.document_id == changed_scope.document_id
    assert old_scope.revision_id != changed_scope.revision_id

    def open_warning(scope, scope_patch, name):
        documents = [
            (
                scope.document_id,
                [(scope.revision_id, _policy_scope_digest(scope))],
            )
        ]
        _, _, reader, counts = _install_policy_world(
            tmp_path, scope_patch, name, versions=(scope.version,), documents=documents
        )
        return counts, lambda: source.open_answer_citation_source(
            answer,
            pack,
            request_id,
            "E1",
            world["store"],
            world["derived"],
            str(fixture["root"]),
            fixture["owner"],
            reader,
            CITED_SUPPLIED,
            end=time.monotonic() + 20.0,
        )

    with monkeypatch.context() as allowed_patch:
        counts, action = open_warning(old_scope, allowed_patch, "reader-allowed")
        record = action()
        assert record.span_bytes == fixture["oracle"]["warning_bytes"]
        assert (record.snapshot_id, record.revision_id, record.block_id) == (
            fixture["final"],
            old_scope.revision_id,
            world["ml_block"].block_id,
        )
        assert (record.start, record.end) == (
            fixture["warning"].start,
            fixture["warning"].end,
        )
        assert counts["match_operations"] == [("sources:read",)]
    with monkeypatch.context() as denied_patch:
        counts, action = open_warning(changed_scope, denied_patch, "reader-newer")
        with pytest.raises(
            source.CitationSourceError, match="answer citation source refused"
        ):
            action()
        assert counts["match_operations"] == [("sources:read",)]
    # The held pin is unchanged by every phase.
    assert fixture["owner"].check() == fixture["held"]
