"""Canonical in-memory enriched staged file candidate composition witness
(PAR-011-ENRICHED-STAGED-FILES-A).

ONE actual combined seam over the reviewed actual synthetic owner
fixtures: the exact selected enriched row map, the trusted local owner
inventory and the existing fixed verified partition route for the
selected rows, the actual ordered per-row owner observations building
the fresh original-backed enriched membership (including one
explicitly selected original that has no enriched row), and the
canonical enriched staged candidate assembled by
``raw_snapshot_file_builder.build_enriched``:

- one real two-original positive over the genuine owned rows, the
  positional vector and lexical projections, the actual references and
  the shared access partition: the exact deterministic role bytes
  (the enriched row map, the fresh enriched membership with the
  value-only owner references and the original-only entry, the
  positional dense container and the enriched lexical payload), the
  actually admitted exact subset digest, the staged manifest encoding
  validation state unproven with a null validator fingerprint, the
  candidate ID derived from the exact core bytes, the identity
  reproducibility of a rebuilt candidate, and the controlled actual
  owners read in COMPLETE state with unchanged durable inventories and
  no new inference or publication;
- the default raw builder stays byte-stable over its default raw
  fixture, with its returned bytes and separate fresh file validation
  preserved;
- a wrong query context (the raw kind over the enriched gate, a
  displaced space or definition identity, a missing fingerprint and a
  non-canonical or over-keyed carrier) refuses content-free;
- a stale current policy observation and a missing journal directory
  refuse at the real owner boundary with no tokenizer start, no new
  transport and unaltered durable accepted evidence;
- a withdrawn declaration conflicting with an active original (the
  row-backed and the original-only), a bundle set that stops covering
  the selected rows and a conflicting owner inventory (a missing, a
  duplicated and a foreign target) each refuse before staged payloads
  are admitted.

All synthetic and offline: the fixture's owned 127.0.0.1 loopback and
cached synthetic native fixture are the only execution; the builder
under test starts no worker, publishes nothing and issues no new
annotation transport.  The test fixture vectors establish synthetic
software behavior only.  No directory writes, selection, catalog/
query entry, real service, representative measurement or live
hardware work.  Baseline NOT_RUN.  DHA NONE.
"""

import hashlib
import json
import sys
import numpy as np
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _durable_evidence,
    _forbidden_session,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DEFINITION_FINGERPRINT,
    SPACE_ID,
    _counts,
    dual,  # noqa: F401
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _durable,
    _owners,
)
from test_raw_snapshot_files_composition import complete  # noqa: E402
from test_raw_snapshot_source_rows_composition import (  # noqa: F401
    actual,
    mapwire,
)
from test_raw_snapshot_rows import enc  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import (  # noqa: E402
    ingestion_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_file_builder as bfb,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_membership as rsm,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_publication as publication,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_rows as rrs,
)
from slaif_raggedized_helper import (  # noqa: E402
    vector_codec,
)
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    parse_manifest,
)

DOC_E = "# Third\n\n" + "\n\n".join("third document. " * 30 for _ in range(15)) + "\n"


def _third_original(d, tmp_path):
    """One explicitly selected original with no enriched row: the real
    bundle of a third document under the same partition key."""
    store = d["store"]
    raw = DOC_E.encode("utf-8")
    root = tmp_path / "root"
    (root / "e").write_bytes(raw)
    source = dict(
        logical_id="e",
        relative_path="e",
        display_uri="urn:owned-e",
        corpus="ctx",
        access_labels=["internal"],
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="text/markdown",
        version="1",
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
    )
    rev = store.admit(root, parse_manifest(json.dumps(
        dict(schema_version=1, sources=[source])).encode()).sources[0])
    metadata, members, _, result = make_bundle(store, rev, d["defs"], d["runtime"])
    assert len(result.chunks) >= 1
    bundle_id = ingestion_store.publish(store, d["derived"], metadata, members)
    return rev, bundle_id


def _ids(d, bundle_e_id):
    return tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}
                        | {bundle_e_id}))


def econtext(**overrides):
    obj = dict(
        schema=1,
        kind="slaif-enriched-snapshot-query-context-v1",
        space_id=SPACE_ID,
        definition_fingerprint=DEFINITION_FINGERPRINT,
        query_policy_fingerprint="b" * 64,
        query_execution_fingerprint="c" * 64,
        precision_qualification_ref="sha256:" + "d" * 64,
    )
    obj.update(overrides)
    return enc(obj)


def _build(d, ids, withdrawn=(), **overrides):
    overrides.setdefault("owners", _owners(d))
    return bfb.build_enriched(
        d["store"], d["derived"], d["map_bytes"], ids, withdrawn, econtext(),
        grants=GRANTS_OK, restrictions=None,
        template_id=TEMPLATE_ID, policy=v2.POLICY, **overrides)


def test_staged_candidate_positive(dual, tmp_path, monkeypatch):  # noqa: F811
    """One real two-original staged candidate: the exact deterministic
    role bytes, the actually admitted subset digest, the unproven
    staged manifest, the identity reproducibility and the unchanged
    durable inventories with no new inference or publication."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    result = _build(d, ids)
    # The controlled actual owners are read in COMPLETE state.
    for h in (d["handles"]["a"], d["handles"]["c"]):
        envelope, _ = _durable_evidence(h[2], h[1].plan_bytes, d["derived"])
        assert envelope["events"][-1]["state"]["status"] == "COMPLETE"
    # The exact deterministic role bytes over the one shared access
    # partition.
    by_path = dict(result.files)
    assert [p for p, _ in result.files] == [
        "map", "members", "z/0dense", "z/0terms"]
    assert by_path["map"] == d["map_bytes"]
    # The actual positional vector and lexical projections: the staged
    # dense container aligns with the wire row order through the
    # stored batch positions.
    dense_matrix = np.stack(
        [d["matrix"][row.batch_row] for row in d["wire_rows"]])
    assert by_path["z/0dense"] == vector_codec.encode(
        dense_matrix, bs.POLICY).container
    reference = esp.load_verified_enriched_partition(
        d["store"], d["derived"], d["map_bytes"], d["partition"],
        owners=_owners(d), grants=GRANTS_OK, restrictions=None,
        template_id=TEMPLATE_ID, policy=v2.POLICY,
        space_id=SPACE_ID, definition_fingerprint=DEFINITION_FINGERPRINT)
    assert by_path["z/0terms"] == reference.lexical_bytes
    # The actual references: the real ordered per-row owner
    # observations, and the fresh original-backed membership built
    # with precisely those ordinal/job/plan/member values.
    references = [
        (row.ordinal, ev.job_id, ev.plan_sha256, ev.accepted_member_sha256)
        for row, ev in zip(reference.rows, reference.owner_evidence)
    ]
    expected_member = rsm._build_enriched(
        d["store"], d["derived"], d["map_bytes"], ids, (),
        tuple(rsm.OwnerReference(*value) for value in references))
    assert by_path["members"] == expected_member.membership_bytes
    members = json.loads(by_path["members"])
    assert members["kind"] == "slaif-enriched-source-membership-v1"
    entry_e = next(e for e in members["entries"]
                   if e["revision_id"] == rev_e.revision_id)
    assert entry_e["ordinals"] == []
    assert {e["bundle_container_id"] for e in members["entries"]} == set(ids)
    assert [r["ordinal"] for r in members["owner_references"]] == [0, 1]
    handle_by_revision = {
        d["journeys"]["a"]["rev_a"].revision_id: d["handles"]["a"],
        d["journeys"]["c"]["rev_a"].revision_id: d["handles"]["c"],
    }
    for (ordinal, job_id, plan_sha, member_sha), row in zip(
            references, reference.rows):
        h = handle_by_revision[row.revision_id]
        assert job_id == h[1].job_id
        assert plan_sha == hashlib.sha256(h[1].plan_bytes).hexdigest()
        assert type(member_sha) is str and len(member_sha) == 64
    # The exact enriched core: the unproven staged manifest, the
    # actually admitted exact subset digest and the candidate ID
    # derived from the exact core bytes.
    core = json.loads(result.core_bytes)
    assert core["kind"] == "slaif-enriched-snapshot-core-v1"
    assert core["representation"] == "enriched"
    assert core["validation"] == {
        "state": "unproven", "validator_fingerprint": None}
    assert core["row_count"] == 2
    assert core["sources"]["active_revisions"] == sorted((
        d["journeys"]["a"]["rev_a"].revision_id,
        d["journeys"]["c"]["rev_a"].revision_id,
        rev_e.revision_id,
    ))
    assert core["embedding"]["space_id"] == SPACE_ID
    assert core["embedding"]["definition_fingerprint"] == DEFINITION_FINGERPRINT
    assert core["embedding"]["normalization_policy_id"] == d["header"][
        "normalization_policy_id"]
    subset = rrs._enriched_subset(d["map_bytes"], d["partition"])
    assert core["partitions"] == [dict(
        partition_id=d["partition"], row_count=2,
        row_map_sha256=subset.subset_sha256,
        dense_path="z/0dense", lexical_path="z/0terms")]
    for descriptor in core["files"]:
        payload = by_path[descriptor["path"]]
        assert descriptor["bytes"] == len(payload)
        assert descriptor["sha256"] == hashlib.sha256(payload).hexdigest()
    assert result.candidate_id == "sha256:" + hashlib.sha256(
        result.core_bytes).hexdigest()
    assert (result.row_count, result.partition_count,
            result.member_count) == (2, 1, 3)
    assert result.qualification == "NOT_QUALIFIED"
    assert result.validation_state == "unproven"
    assert result.validator_fingerprint is None
    # The identity reproducibility of a rebuilt candidate.
    again = _build(d, ids)
    assert again.core_bytes == result.core_bytes
    assert again.files == result.files
    assert again.candidate_id == result.candidate_id
    # No new inference or publication on the genuine verified inputs.
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == \
            pre_evidence[h[2]]


def test_default_raw_byte_parity(actual, tmp_path):  # noqa: F811
    """The default raw builder keeps its byte-stable returned bytes and
    its separate fresh file validation."""
    originals, derived, mapping, bundle, _, _ = actual

    def context():
        return enc(
            dict(
                schema=1,
                kind="slaif-raw-snapshot-query-context-v1",
                space_id=mapping["space_id"],
                definition_fingerprint=mapping["definition_fingerprint"],
                query_policy_fingerprint="b" * 64,
                query_execution_fingerprint="c" * 64,
                precision_qualification_ref="sha256:" + "d" * 64,
            )
        )

    result = bfb.build(originals, derived, mapwire(mapping), (bundle,), (),
                       context())
    core, files = complete(originals, derived, mapping, (bundle,))
    q = json.loads(context())
    for key in ("query_policy_fingerprint", "query_execution_fingerprint",
                "precision_qualification_ref"):
        core["embedding"][key] = q[key]
    core["validation"]["validator_fingerprint"] = \
        bfb.VALIDATION_POLICY_FINGERPRINT
    core["files"].sort(key=lambda d: d["path"])
    assert result.core_bytes == enc(core) and result.files == files
    assert result.qualification == "NOT_QUALIFIED"
    assert result.execution_origin == "SUPPLIED_UNVERIFIED"
    root = tmp_path / "publisher"
    root.mkdir(mode=0o700)
    published = publication.publish_directory(
        originals, derived, str(root), result.core_bytes, result.files)
    assert published.snapshot_id == result.snapshot_id


def test_wrong_query_context_refuses(dual, tmp_path):  # noqa: F811
    """The raw kind over the enriched gate, a displaced space or
    definition identity, a missing fingerprint and a non-canonical or
    over-keyed carrier each refuse content-free."""
    d = dual
    _, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    raw_context = enc(
        dict(
            schema=1,
            kind="slaif-raw-snapshot-query-context-v1",
            space_id=SPACE_ID,
            definition_fingerprint=DEFINITION_FINGERPRINT,
            query_policy_fingerprint="b" * 64,
            query_execution_fingerprint="c" * 64,
            precision_qualification_ref="sha256:" + "d" * 64,
        )
    )
    over = json.loads(econtext())
    over["extra"] = "x"
    for query in (
        raw_context,
        econtext(space_id="f" * 64),
        econtext(definition_fingerprint="sha256:" + "e" * 64),
        econtext(query_policy_fingerprint=None),
        econtext().replace(b",", b", "),
        enc(over),
    ):
        with pytest.raises(bfb.SnapshotBuildError):
            bfb.build_enriched(
                d["store"], d["derived"], d["map_bytes"], ids, (), query,
                owners=_owners(d), grants=GRANTS_OK, restrictions=None,
                template_id=TEMPLATE_ID, policy=v2.POLICY)


def test_stale_or_missing_owner_refuses(dual, tmp_path, monkeypatch):  # noqa: F811
    """The stale current policy observation and the missing journal
    directory refuse at the real owner boundary with no tokenizer
    start, no new transport and unaltered durable accepted evidence."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    _, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    # (a) The stale current policy observation refuses before any
    #     render evidence on the verified COMPLETE evidence.
    with pytest.raises(bfb.SnapshotBuildError):
        _build(d, ids, policy_observation=lambda: v2.POLICY_OTHER)
    # (b) The missing journal directory refuses without initializing
    #     it.
    absent = tmp_path / "absent-staged-journal"
    ha = d["handles"]["a"]
    missing = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent,
                             ha[1].plan_bytes, ha[0]),
        *tuple(o for o in _owners(d)
               if o.chunk_id != d["targets"]["a"].chunk_id),
    )
    with pytest.raises(bfb.SnapshotBuildError):
        _build(d, ids, owners=missing)
    assert not absent.exists()
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == \
            pre_evidence[h[2]]


def test_conflicting_original_and_withdrawn_refuses(dual, tmp_path, monkeypatch):  # noqa: F811
    """A withdrawn declaration conflicting with an active original
    (the row-backed and the original-only), a bundle set that stops
    covering the selected rows and a conflicting owner inventory each
    refuse before staged payloads are admitted."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    base = _owners(d)
    ha = d["handles"]["a"]
    for withdrawn, bundle_ids, owners in (
        ((d["journeys"]["a"]["rev_a"].revision_id,), ids, base),
        ((rev_e.revision_id,), ids, base),
        ((), tuple(i for i in ids
                   if i != d["wire_rows"][0].bundle_container_id), base),
        ((), ids, base[:1]),
        ((), ids, (base[0], base[0])),
        ((), ids, (
            esp.OwnerDeclaration("sha256:" + "9" * 64, ha[2],
                                 ha[1].plan_bytes, ha[0]),
            base[1],
        )),
    ):
        with pytest.raises(bfb.SnapshotBuildError):
            bfb.build_enriched(
                d["store"], d["derived"], d["map_bytes"], bundle_ids,
                withdrawn, econtext(),
                owners=owners, grants=GRANTS_OK, restrictions=None,
                template_id=TEMPLATE_ID, policy=v2.POLICY)
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == \
            pre_evidence[h[2]]
