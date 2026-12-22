"""Whole enriched file-set correspondence against fresh originals and
verified COMPLETE owners (PAR-011-ENRICHED-WHOLE-FILE-VALIDATION-A).

The fixed private enriched whole-file admission path
(``raw_snapshot_files.validate_enriched_files``) is exercised on the
actual two-document dual fixture, private storage and a coherent
canonical enriched manifest: the canonical enriched row-map, the
fresh original-backed enriched membership with value-only owner
references and the dense and lexical files rebuilt through the
actual shared verified partition:

- one real two-row positive construction: the shared bounded
  whole-file evidence completes before any source or annotation
  owner is opened, the fresh enriched source validator rebuilds the
  membership byte-for-byte, the ordered verified partition entry
  returns byte-identical dense and lexical projections with the
  verified owner observations matched to the bound membership
  references on every ordinal, the original citation bytes keep
  their distinct document scopes, the result is deterministically
  equal on repetition and no model, tokenizer, transport or
  publication occurs;
- a rehashed mismatched lexical payload and a rehashed reference
  swap each pass structural file admission but refuse at the
  correspondence boundary after the fresh source validator has run,
  with the journals and derived inventory byte-unchanged;
- a missing current owner refuses without initializing the journal
  and a non-COMPLETE (RUNNING) current owner refuses with the
  journal and derived inventory byte-unchanged.
- the matching absent runtime declaration is forwarded unchanged
  through the fixed path and a declared runtime differing from the
  bound plans' declaration refuses at the real owner boundary with
  the journals and derived inventory byte-unchanged.

The enriched entry never reinterprets the raw family: a raw core
over the same files refuses on the enriched entry and the enriched
core and map bytes refuse on the unchanged raw entry.  All
synthetic and offline: the fixture's owned 127.0.0.1 loopback and
cached synthetic native fixture are the only execution, the
synthetic stored vectors remain software evidence only and the
entry under test starts no worker, publishes nothing and issues no
new annotation transport.  No manifest, catalog, publisher, normal
CLI, persisted owner map, model or hardware is added.  DHA NONE.
"""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
    make_builder,
    make_generator,
)
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _durable_evidence,
    _forbidden_session,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _durable,
    _owners,
    _reference_renders,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DEFINITION_FINGERPRINT,
    SPACE_ID,
    _counts,
    _tree,
    digest,
    dual,  # noqa: F401
)
from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import embedding_batch_store as bs  # noqa: E402
from slaif_raggedized_helper import embedding_vectors  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import ingestion_store  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_files as files  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_lexical as rsl,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_membership as m,
)
from slaif_raggedized_helper import raw_snapshot_rows as rrs  # noqa: E402
from slaif_raggedized_helper import technical_analyzer  # noqa: E402
from slaif_raggedized_helper import vector_codec  # noqa: E402


def enc(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode(
        "ascii"
    )


def rehash(core, payloads):
    for d in core["files"]:
        b = dict(payloads)[d["path"]]
        d.update(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
    return enc(core)


def entry(
    d,
    core_bytes,
    supplied,
    owners=None,
    grants=GRANTS_OK,
    restrictions=None,
    template_id=TEMPLATE_ID,
    policy=v2.POLICY,
    runtime=None,
    observation=None,
):
    return files.validate_enriched_files(
        d["store"],
        d["derived"],
        core_bytes,
        supplied,
        owners=_owners(d) if owners is None else owners,
        grants=grants,
        restrictions=restrictions,
        template_id=template_id,
        policy=policy,
        runtime=runtime,
        policy_observation=observation,
    )


def core_for(d, member, dense_bytes, lexical_bytes):
    parsed = rrs._parse_enriched(d["map_bytes"])
    return {
        "schema": 1,
        "kind": "slaif-enriched-snapshot-core-v1",
        "representation": "enriched",
        "embedding": {
            "space_id": parsed.space_id,
            "definition_fingerprint": parsed.definition_fingerprint,
            "query_policy_fingerprint": "e" * 64,
            "query_execution_fingerprint": "e" * 64,
            "corpus_execution_fingerprints": sorted({r.execution_fingerprint for r in parsed.rows}),
            "normalization_policy_id": parsed.normalization_policy_id,
            "precision_qualification_ref": None,
        },
        "analyzer": {
            "fingerprint": technical_analyzer.analyzer_id(technical_analyzer.Policy())[7:],
            "backend": "bm25s-lucene",
            "bm25s_version": "0.2.14",
            "numpy_version": "2.5.4",
            "scipy_version": "1.18.1",
        },
        "chunk_policy_fingerprint": parsed.chunk_policy_fingerprint,
        "representation_policy_fingerprint": parsed.representation_policy_fingerprint,
        "sources": {
            "active_revisions": [e.revision_id for e in member.entries],
            "withdrawn_revisions": list(member.withdrawn_revisions),
        },
        "row_count": len(parsed.rows),
        "row_map_path": "map",
        "membership_path": "members",
        "files": [
            dict(
                path="map",
                role="row_map",
                schema="slaif-enriched-row-map-v1",
                bytes=len(d["map_bytes"]),
                sha256=digest(d["map_bytes"]),
            ),
            dict(
                path="members",
                role="source_membership",
                schema="slaif-enriched-source-membership-v1",
                bytes=len(member.membership_bytes),
                sha256=digest(member.membership_bytes),
            ),
            dict(
                path="z/dense",
                role="dense",
                schema="slaif-normalized-fp32le-d1024-npy-v1",
                bytes=len(dense_bytes),
                sha256=digest(dense_bytes),
            ),
            dict(
                path="z/terms",
                role="lexical_terms",
                schema="slaif-enriched-lexical-terms-v1",
                bytes=len(lexical_bytes),
                sha256=digest(lexical_bytes),
            ),
        ],
        "partitions": [
            dict(
                partition_id=d["partition"],
                row_count=sum(r.partition_id == d["partition"] for r in parsed.rows),
                row_map_sha256=dict(parsed.partition_hashes)[d["partition"]],
                dense_path="z/dense",
                lexical_path="z/terms",
            ),
        ],
        "validation": dict(state="passed", validator_fingerprint="f" * 64),
    }


@pytest.fixture
def whole(dual):  # noqa: F811
    d = dual
    refs = _reference_renders(d)
    names = {d["targets"][name].chunk_id: name for name in ("a", "c")}
    references = tuple(
        m.OwnerReference(
            row.ordinal,
            d["handles"][names[row.chunk_id]][1].job_id,
            digest(d["handles"][names[row.chunk_id]][1].plan_bytes),
            refs[names[row.chunk_id]].annotation_digest,
        )
        for row in d["wire_rows"]
    )
    bundle_ids = tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}))
    member = m._build_enriched(d["store"], d["derived"], d["map_bytes"], bundle_ids, (), references)
    value = esp.load_verified_enriched_partition(
        d["store"],
        d["derived"],
        d["map_bytes"],
        d["partition"],
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        space_id=SPACE_ID,
        definition_fingerprint=DEFINITION_FINGERPRINT,
        policy_observation=lambda: v2.POLICY,
    )
    core = core_for(d, member, value.dense.container_bytes, value.lexical_bytes)
    payloads = dict(
        map=d["map_bytes"],
        members=member.membership_bytes,
        **{"z/dense": value.dense.container_bytes, "z/terms": value.lexical_bytes},
    )
    return dict(
        d=d,
        refs=refs,
        references=references,
        member=member,
        core=core,
        payloads=payloads,
        supplied=tuple(sorted(payloads.items())),
    )


def test_whole_enriched_files_positive(whole, monkeypatch):
    """The genuine COMPLETE dual rows admit through the fixed
    enriched whole-file path: the shared whole-file evidence
    completes before any owner opens, the fresh source validator
    rebuilds the membership byte-for-byte, both projections are
    byte-identical, the verified owner observations match the bound
    membership references on every ordinal, the citation bytes keep
    their distinct document scopes, the matching absent runtime
    declaration is forwarded unchanged and the result repeats
    deterministically with no tokenizer start, no new transport, no
    publication and no durable change."""
    d = whole["d"]
    reached = _forbidden_session(monkeypatch)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden)
    with monkeypatch.context() as patch:
        patch.setattr(os, "write", forbidden)
        result = entry(d, enc(whole["core"]), whole["supplied"], observation=lambda: v2.POLICY)
    assert not reached
    assert result.snapshot_id == "sha256:" + digest(enc(whole["core"]))
    assert type(result.row_map) is rrs.EnrichedRowMap
    assert type(result.membership) is m.EnrichedMembership
    assert result.membership.membership_bytes == whole["payloads"]["members"]
    assert result.membership.references == whole["references"]
    assert len(result.partitions) == 1
    part = result.partitions[0]
    subset = rrs._enriched_subset(d["map_bytes"], d["partition"])
    assert part.row_map_sha256 == subset.subset_sha256
    assert part.dense.row_count == 2
    assert part.dense.space_id == SPACE_ID
    assert part.dense.definition_fingerprint == DEFINITION_FINGERPRINT
    assert part.dense.normalization_policy_id == embedding_vectors.POLICY_ID
    assert part.dense.container_bytes == whole["payloads"]["z/dense"]
    assert part.lexical_bytes == whole["payloads"]["z/terms"]
    assert part.lexical_sha256 == digest(part.lexical_bytes)
    assert [r.chunk_id for r in part.rows] == [r.chunk_id for r in d["wire_rows"]]
    names = {d["targets"][name].chunk_id: name for name in ("a", "c")}
    for row, evidence in zip(part.rows, part.owner_evidence):
        handle = d["handles"][names[row.chunk_id]]
        assert evidence.job_id == handle[1].job_id
        assert evidence.plan_sha256 == digest(handle[1].plan_bytes)
        assert (
            evidence.accepted_member_sha256 == whole["refs"][names[row.chunk_id]].annotation_digest
        )
    # The original citation bytes keep their distinct document
    # scopes under the one shared partition key.
    assert part.bound_rows[0].scope_bytes != part.bound_rows[1].scope_bytes
    assert {json.loads(b.source_bytes)["logical_id"] for b in part.bound_rows} == {"a", "c"}
    record = rsl._record(part.lexical_bytes, rsl._ENRICHED_KIND)
    assert (
        record.analyzer_fingerprint
        == technical_analyzer.analyzer_id(technical_analyzer.Policy())[7:]
    )
    assert tuple(r.chunk_id for r in record.rows) == tuple(r.chunk_id for r in part.rows)
    # The dense vector order follows the actual shared row-map
    # ordering over the reversed stored layout.
    decoded = vector_codec.decode(
        part.dense.container_bytes, part.dense.container_sha256, bs.POLICY
    )
    for i, wire_row in enumerate(d["wire_rows"]):
        assert np.array_equal(decoded.matrix[i], d["matrix"][wire_row.batch_row])
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]
    again = entry(d, enc(whole["core"]), whole["supplied"], observation=lambda: v2.POLICY)
    assert again == result


def test_rehashed_mismatched_lexical_refused_at_correspondence(whole, monkeypatch):
    """A rehashed mismatched lexical payload passes structural file
    admission (the descriptor digest matches) and the fresh source
    validator, but refuses at the correspondence boundary where the
    rebuilt projection must equal the supplied file, with the
    journals and derived inventory byte-unchanged."""
    d = whole["d"]
    loads = []
    real = ingestion_store.load

    def counting(*args, **kwargs):
        loads.append(True)
        return real(*args, **kwargs)

    monkeypatch.setattr(ingestion_store, "load", counting)
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    payloads = dict(whole["payloads"])
    terms = json.loads(payloads["z/terms"])
    terms["rows"][0]["terms"][0]["text"] = "forged"
    payloads["z/terms"] = enc(terms)
    updated = tuple(sorted(payloads.items()))
    with pytest.raises(files.SnapshotFilesError):
        entry(d, rehash(whole["core"], updated), updated)
    # Structural admission and the fresh source validator ran; only
    # the correspondence boundary refused.
    assert loads
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_rehashed_reference_swap_refused_at_correspondence(whole, monkeypatch):
    """A rehashed owner-reference swap (the two value-only
    references exchange job, plan and member digests) passes
    structural file admission and the fresh source rebuild, but
    refuses where the verified owner observations are compared to
    the ordinals in the bound membership, with the journals and
    derived inventory byte-unchanged."""
    d = whole["d"]
    loads = []
    real = ingestion_store.load

    def counting(*args, **kwargs):
        loads.append(True)
        return real(*args, **kwargs)

    monkeypatch.setattr(ingestion_store, "load", counting)
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    payloads = dict(whole["payloads"])
    member = json.loads(payloads["members"])
    refs = member["owner_references"]
    for key in ("job_id", "plan_sha256", "member_sha256"):
        refs[0][key], refs[1][key] = refs[1][key], refs[0][key]
    payloads["members"] = enc(member)
    updated = tuple(sorted(payloads.items()))
    with pytest.raises(files.SnapshotFilesError):
        entry(d, rehash(whole["core"], updated), updated)
    assert loads
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_missing_current_owner_refuses_without_initializing(whole, tmp_path, monkeypatch):
    """A missing journal directory for the current owner refuses on
    the fixed existing-COMPLETE route without initializing it, with
    the genuine journals and the derived inventory byte-unchanged
    and no tokenizer start or new transport."""
    d = whole["d"]
    reached = _forbidden_session(monkeypatch)
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    absent = tmp_path / "absent-whole-file-journal"
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    owners = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent, ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2], hc[1].plan_bytes, hc[0]),
    )
    with pytest.raises(files.SnapshotFilesError):
        entry(d, enc(whole["core"]), whole["supplied"], owners=owners)
    assert not absent.exists()
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (ha, hc):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_non_complete_current_owner_refuses_and_journals_stay(whole, tmp_path, server):
    """A non-COMPLETE (verified RUNNING) current owner refuses on
    the fixed existing-COMPLETE route before any repair, append,
    annotation transport or output publication, with the journal and
    the derived inventory byte-unchanged."""
    d = whole["d"]
    j, t = d["journeys"]["a"], d["targets"]["a"]
    hc = d["handles"]["c"]
    support = v2._widest_source_fragment(t)
    ctx = d["handles"]["a"][4]
    srv = server(
        v2._completed_scenario(
            [v2._message_item("m_cpl_run", v2._annotation_json(ctx, [support.block_id]))]
        )
    )
    generator, _ = make_generator(srv.url)
    builder = make_builder(j["registry"], model=v2.MODEL_ROUTE)
    built, plan = v2._plan_for(builder, j["rev_a"], j["extraction_id"], j["blocks"], t)
    journal_run = v2._journal_root(tmp_path, "journal-whole-file-run")
    with v2._dispatch(
        journal_run,
        plan.plan_bytes,
        builder,
        generator,
        rev_a=j["rev_a"],
        registry=j["registry"],
        blocks=j["blocks"],
        target=t,
    ) as out:
        assert out.status == "RUNNING"
        with pytest.raises(ConnectionError):
            with out.publish(d["derived"]):
                raise ConnectionError("synthetic interruption before the terminal commit")
    envelope = v2._read_journal(journal_run, plan.plan_bytes)
    assert envelope["events"][-1]["state"]["status"] == "RUNNING"
    run_tree = _tree(journal_run)
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    owners = (
        esp.OwnerDeclaration(t.chunk_id, journal_run, plan.plan_bytes, builder),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2], hc[1].plan_bytes, hc[0]),
    )
    with pytest.raises(files.SnapshotFilesError):
        entry(d, enc(whole["core"]), whole["supplied"], owners=owners)
    assert srv.count("/v1/responses") == 1
    assert _tree(journal_run) == run_tree
    assert v2._read_journal(journal_run, plan.plan_bytes) == envelope
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees


def test_differing_runtime_declaration_refused(whole):
    """The fixture's bound plans carry an absent runtime (which
    normalizes to None): a declared runtime differing from the
    current caller declaration refuses at the real owner boundary,
    with the journals and derived inventory byte-unchanged and no
    new transport."""
    d = whole["d"]
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    with pytest.raises(files.SnapshotFilesError):
        entry(d, enc(whole["core"]), whole["supplied"], runtime="sha256:" + "e" * 64)
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_aggregate_rendered_cutoff_refused_before_retention(whole, monkeypatch):
    """The explicit aggregate rendered limits are checked
    cumulatively over the bound rows (cumulative characters before
    encoding each row, cumulative UTF-8 bytes before the partition is
    retained): a reduced cap below the genuine two-row total refuses
    before the partition is retained, with the genuine owner and file
    correspondence intact and the journals and derived inventory
    byte-unchanged."""
    d = whole["d"]
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    names = {d["targets"][n].chunk_id: n for n in ("a", "c")}
    first = whole["refs"][names[d["wire_rows"][0].chunk_id]].text
    second = whole["refs"][names[d["wire_rows"][1].chunk_id]].text
    assert first and second and first != second
    # The cumulative characters pass for the first wire row and the
    # second row crosses the reduced cap.
    monkeypatch.setattr(files, "_MAX_ENRICHED_CHARS", len(first))
    with pytest.raises(files.SnapshotFilesError):
        entry(d, enc(whole["core"]), whole["supplied"])
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_file_shape_refused_before_store_or_owner_access(whole, monkeypatch):
    """The shared bounded whole-file shape, order, path, role,
    declared byte and digest evidence refuses before any source
    store or annotation owner is opened on the enriched entry."""
    d = whole["d"]
    core, supplied = whole["core"], whole["supplied"]

    def forbidden(*args, **kwargs):
        raise AssertionError("store or owner accessed")

    monkeypatch.setattr(derived_store.Store, "load", forbidden)
    monkeypatch.setattr(ingestion_store, "load", forbidden)
    monkeypatch.setattr(esp, "load_verified_enriched_partition", forbidden)
    bad = [
        supplied[:-1],
        supplied + (("zz", b"x"),),
        tuple(reversed(supplied)),
        (supplied[0], supplied[0], *supplied[2:]),
        list(supplied),
        ((supplied[0][0], bytearray(supplied[0][1])), *supplied[1:]),
        (("wrong", supplied[0][1]), *supplied[1:]),
        ((supplied[0][0], supplied[0][1] + b"x"), *supplied[1:]),
        ((supplied[0][0], b"x" * len(supplied[0][1])), *supplied[1:]),
    ]
    for value in bad:
        with pytest.raises(files.SnapshotFilesError):
            entry(d, enc(core), value)
    c = json.loads(enc(core))
    c["files"][0]["bytes"] += 1
    with pytest.raises(files.SnapshotFilesError):
        entry(d, enc(c), supplied)


def test_declared_mismatches_and_closed_stores(whole):
    """Analyzer and encoder declarations are validated from the
    exact manifest and map; declared mismatches and a closed derived
    store each refuse on the enriched entry."""
    d = whole["d"]
    for mutate in (
        lambda c: c["embedding"].update(space_id="e" * 64),
        lambda c: c["embedding"].update(definition_fingerprint="sha256:" + "e" * 64),
        lambda c: c["embedding"].update(corpus_execution_fingerprints=["e" * 64]),
        lambda c: c.update(chunk_policy_fingerprint="e" * 64),
        lambda c: c["partitions"][0].update(row_map_sha256="e" * 64),
        lambda c: c["sources"].update(active_revisions=[]),
        lambda c: c["validation"].update(state="failed"),
    ):
        c = json.loads(enc(whole["core"]))
        mutate(c)
        with pytest.raises(files.SnapshotFilesError):
            entry(d, enc(c), whole["supplied"])
    d["derived"].close()
    with pytest.raises(files.SnapshotFilesError):
        entry(d, enc(whole["core"]), whole["supplied"])


def test_family_gate_refuses_cross_family_cores(whole):
    """No cross-family reinterpretation: a raw core over the same
    files refuses on the enriched entry and the enriched core and
    map bytes refuse on the unchanged raw entry."""
    d = whole["d"]
    raw_core = json.loads(enc(whole["core"]))
    raw_core["kind"] = "slaif-raw-snapshot-core-v1"
    raw_core["representation"] = "raw"
    raw_schemas = {
        "row_map": "slaif-raw-row-map-v1",
        "source_membership": "slaif-raw-source-membership-v1",
        "lexical_terms": "slaif-raw-lexical-terms-v1",
    }
    for f in raw_core["files"]:
        f["schema"] = raw_schemas.get(f["role"], f["schema"])
    with pytest.raises(files.SnapshotFilesError):
        entry(d, enc(raw_core), whole["supplied"])
    with pytest.raises(files.SnapshotFilesError):
        files.validate_files(d["store"], d["derived"], enc(whole["core"]), whole["supplied"])
