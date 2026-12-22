"""Fixed private existing-COMPLETE enriched partition reopen
(PAR-011-VERIFIED-ENRICHED-PARTITION-A).

The actual two-document dual fixture (the genuine owned journals of
the two different exact document/revision scopes under one shared
partition key, their published bundles and stored batch) drives the
fixed verified entry ``enriched_snapshot_partitions.
load_verified_enriched_partition``:

- the verified re-open returns the same original-backed ordered rows
  and byte-identical dense/lexical projections as the ordinary
  offline entry on the genuine COMPLETE rows, plus the bounded
  per-row verified owner observations (verified job ID, bare
  SHA-256 of the exact admitted plan bytes and bare SHA-256 of the
  verified accepted member) matched to the exact partition row's
  ordinal, with distinct actual owner references for the two
  documents;
- a missing journal directory refuses on the verified entry without
  initializing it; a valid RUNNING artifact refuses with the exact
  journal and derived inventory byte-unchanged, and the ordinary
  offline entry's authorized repair then completes the same journal;
- a stale current policy observation, a restricted reader and a
  replaced owner refuse at the real owner boundary; an unrelated
  stored position, an altered subset, the raw row-map kind and an
  unknown partition refuse on the verified entry as on the offline
  one.

All synthetic and offline: the fixture's owned 127.0.0.1 loopback
and cached synthetic native fixture are the only execution; the entry
under test starts no worker, publishes nothing and issues no new
annotation transport.  No manifest file admission, directory
publication, selection, catalog query, new live runtime,
representative result or canonical change in this lane.  DHA NONE.
"""

import dataclasses
import hashlib
import sys
from pathlib import Path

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
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DEFINITION_FINGERPRINT,
    SPACE_ID,
    _counts,
    _entry,
    _tree,
    canonical_map,
    dual,  # noqa: F401
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_retrieval as er,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_rows as rrs,
)
from slaif_raggedized_helper import (  # noqa: E402
    vector_codec,
)

import numpy as np  # noqa: E402


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _owners(d):
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    return (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, ha[2],
                             ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2],
                             hc[1].plan_bytes, hc[0]),
    )


def _verified_entry(d, map_bytes=None, owners=None, partition=None,
                    grants=GRANTS_OK, restrictions=None, template_id=TEMPLATE_ID,
                    policy=v2.POLICY, runtime=None, observation=None):
    return esp.load_verified_enriched_partition(
        d["store"], d["derived"],
        d["map_bytes"] if map_bytes is None else map_bytes,
        d["partition"] if partition is None else partition,
        owners=_owners(d) if owners is None else owners,
        grants=grants, restrictions=restrictions,
        template_id=template_id, policy=policy, space_id=SPACE_ID,
        definition_fingerprint=DEFINITION_FINGERPRINT, runtime=runtime,
        policy_observation=observation)


def _reference_renders(d):
    # The actual live-owner render per genuine handle (cached native
    # fixture; the entry under test later starts no tokenizer).
    out = {}
    for name in ("a", "c"):
        h, j, t = d["handles"][name], d["journeys"][name], d["targets"][name]
        out[name] = er._owned_enriched_render(
            h[2], h[1].plan_bytes, h[0],
            original=j["rev_a"], registry=j["registry"],
            approved_blocks=j["blocks"], target=t,
            grants=GRANTS_OK, restrictions=None,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            store=d["derived"], definition=d["defs"][1],
            native_runtime=d["runtime"])
    return out


def _durable(d):
    roots = [d["derived_root"], d["store_root"],
             d["handles"]["a"][2], d["handles"]["c"][2]]
    trees = {str(root): _tree(root) for root in roots}
    evidence = {h[2]: _durable_evidence(h[2], h[1].plan_bytes, d["derived"])
                for h in (d["handles"]["a"], d["handles"]["c"])}
    return trees, evidence


def test_verified_partition_positive(dual, monkeypatch, tmp_path):  # noqa: F811
    """The genuine COMPLETE dual rows re-open through the fixed
    verified route: byte parity of both projections with the offline
    entry, the bounded per-ordinal actual owner evidence, zero
    tokenizer startup, no new transport, no publication and a
    deterministic repetition."""
    d = dual
    refs = _reference_renders(d)
    reached = _forbidden_session(monkeypatch)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    offline = _entry(d, observation=lambda: v2.POLICY)
    value = _verified_entry(d, observation=lambda: v2.POLICY)
    assert not reached

    # The exact private enriched wire subset, freshly selected, with
    # the common identity.
    assert value.partition_id == d["partition"]
    subset = rrs._enriched_subset(d["map_bytes"], d["partition"])
    assert value.subset_bytes == subset.subset_bytes
    assert value.subset_sha256 == digest(subset.subset_bytes)
    assert value.space_id == SPACE_ID
    assert value.definition_fingerprint == DEFINITION_FINGERPRINT
    assert [r.chunk_id for r in value.rows] == \
        [r.chunk_id for r in d["wire_rows"]]

    # Byte parity of both projections and the bound rows with the
    # ordinary offline entry on the genuine COMPLETE rows.
    assert value.rows == offline.rows
    assert value.bound_rows == offline.bound_rows
    assert value.subset_bytes == offline.subset_bytes
    assert value.dense == offline.dense
    assert value.lexical_bytes == offline.lexical_bytes
    assert value.lexical_sha256 == offline.lexical_sha256
    assert value.lexical_sha256 == digest(value.lexical_bytes)

    # The distinct stored vectors over the reversed stored layout
    # follow the actual shared row-map ordering on the verified route.
    decoded = vector_codec.decode(value.dense.container_bytes,
                                  value.dense.container_sha256, bs.POLICY)
    assert decoded.shape == (2, 1024)
    for i, wire_row in enumerate(d["wire_rows"]):
        assert np.array_equal(decoded.matrix[i], d["matrix"][wire_row.batch_row])

    # The bounded per-row verified owner observations, matched to the
    # exact partition row's ordinal, with distinct actual owner
    # references for the two documents.
    assert len(value.owner_evidence) == len(value.rows) == 2
    chunk_to_name = {d["targets"][n].chunk_id: n for n in ("a", "c")}
    observed = set()
    for i, wire_row in enumerate(value.rows):
        assert wire_row.ordinal == i
        evidence = value.owner_evidence[i]
        name = chunk_to_name[wire_row.chunk_id]
        h = d["handles"][name]
        assert evidence.job_id == h[1].job_id
        assert evidence.plan_sha256 == digest(h[1].plan_bytes)
        assert evidence.accepted_member_sha256 == refs[name].annotation_digest
        assert evidence.job_id not in observed
        observed.add(evidence.job_id)
    e0, e1 = value.owner_evidence
    assert e0.plan_sha256 != e1.plan_sha256
    assert e0.accepted_member_sha256 != e1.accepted_member_sha256

    # No new annotation transport, no publication and a deterministic
    # repetition: the entry spawns no worker and publishes nothing
    # (derived store, original store and both journals byte-identical
    # before and after, durable accepted evidence unchanged).
    assert _counts(d) == pre_counts
    again = _verified_entry(d, observation=lambda: v2.POLICY)
    assert again == value
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == \
            pre_evidence[h[2]]


def test_verified_partition_missing_journal_refuses(dual, tmp_path):  # noqa: F811
    """A missing journal directory refuses on the verified entry
    without initializing it, with the genuine journals and the
    derived inventory byte-unchanged."""
    d = dual
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    absent = tmp_path / "absent-verified-journal"
    owners = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent,
                             ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2],
                             hc[1].plan_bytes, hc[0]),
    )
    with pytest.raises(esp.EnrichedPartitionsError):
        _verified_entry(d, owners=owners)
    assert not absent.exists()
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == \
            pre_evidence[h[2]]


def test_verified_partition_running_locator_refuses(dual, tmp_path, server):  # noqa: F811
    """An existing verified RUNNING locator refuses on the verified
    entry before any repair, append, annotation transport or output
    publication, while the ordinary offline entry's authorized repair
    keeps its established behavior on the same fixture."""
    d = dual
    j, t = d["journeys"]["a"], d["targets"]["a"]
    hc = d["handles"]["c"]
    support = v2._widest_source_fragment(t)
    ctx = d["handles"]["a"][4]
    srv = server(v2._completed_scenario([v2._message_item(
        "m_cpl_run", v2._annotation_json(ctx, [support.block_id]))]))
    generator, _ = make_generator(srv.url)
    builder = make_builder(j["registry"], model=v2.MODEL_ROUTE)
    built, plan = v2._plan_for(builder, j["rev_a"], j["extraction_id"],
                               j["blocks"], t)
    journal_run = v2._journal_root(tmp_path, "journal-cpl-run")
    with v2._dispatch(journal_run, plan.plan_bytes, builder, generator,
                      rev_a=j["rev_a"], registry=j["registry"],
                      blocks=j["blocks"], target=t) as out:
        assert out.status == "RUNNING"
        with pytest.raises(ConnectionError):
            with out.publish(d["derived"]):
                raise ConnectionError(
                    "synthetic interruption before the terminal commit")
    # The existing verified RUNNING locator with its retained output.
    envelope = v2._read_journal(journal_run, plan.plan_bytes)
    assert envelope["events"][-1]["state"]["status"] == "RUNNING"
    assert len(envelope["outputs"]) == 1
    member_data = d["derived"].load(
        envelope["outputs"][0]["output"]["ref"][7:]).members[0].data
    run_tree = _tree(journal_run)
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    owners = (
        esp.OwnerDeclaration(t.chunk_id, journal_run, plan.plan_bytes,
                             builder),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2],
                             hc[1].plan_bytes, hc[0]),
    )
    # The COMPLETE-only route refuses before any repair or
    # publication: the durable annotation files, the journal and the
    # derived inventory are byte-unchanged.
    with pytest.raises(esp.EnrichedPartitionsError):
        _verified_entry(d, owners=owners)
    assert srv.count("/v1/responses") == 1
    assert _tree(journal_run) == run_tree
    assert v2._read_journal(journal_run, plan.plan_bytes) == envelope
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    # The ordinary offline entry's authorized repair on the same
    # fixture keeps its established behavior, and the bound rows then
    # verify on the repaired journal with the retained output
    # unchanged.
    value = esp.load_owned_enriched_partition(
        d["store"], d["derived"], d["map_bytes"], d["partition"],
        owners=owners, grants=GRANTS_OK, restrictions=None,
        template_id=TEMPLATE_ID, policy=v2.POLICY, space_id=SPACE_ID,
        definition_fingerprint=DEFINITION_FINGERPRINT,
        policy_observation=lambda: v2.POLICY)
    assert value.partition_id == d["partition"]
    assert [r.chunk_id for r in value.rows] == \
        [r.chunk_id for r in d["wire_rows"]]
    assert value.lexical_sha256 == digest(value.lexical_bytes)
    for bound, wire in zip(value.bound_rows, d["wire_rows"]):
        assert bound.declaration == wire
    envelope2 = v2._read_journal(journal_run, plan.plan_bytes)
    assert envelope2["events"][-1]["state"]["status"] == "COMPLETE"
    assert d["derived"].load(
        envelope2["outputs"][0]["output"]["ref"][7:]).members[0].data == \
        member_data


def test_verified_partition_current_authority_and_owner_refusals(dual, monkeypatch):  # noqa: F811
    """The stale current policy observation, the restricted reader and
    the replaced owner refuse at the real owner boundary on the
    verified entry with no tokenizer start, no new transport and
    unaltered durable accepted evidence."""
    d = dual
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    reached = _forbidden_session(monkeypatch)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    # (a) The stale current policy observation refuses before any
    #     render evidence on the verified COMPLETE evidence.
    with pytest.raises(esp.EnrichedPartitionsError):
        _verified_entry(d, observation=lambda: v2.POLICY_OTHER)
    # (b) The current reader gate: a restricted reader whose grants do
    #     not cover the record's restrictive effective scope.
    restricted = p.Grants(schema_version=1, corpora=("other",), versions=("1",),
                          labels=("internal",))
    restricted_builder = make_builder(d["journeys"]["a"]["registry"],
                                      grants=restricted, model=v2.MODEL_ROUTE)
    assert not p.reader_allows(ha[3].accepted.enriched_scope, restricted, None)
    owners = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, ha[2],
                             ha[1].plan_bytes, restricted_builder),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2],
                             hc[1].plan_bytes, hc[0]),
    )
    with pytest.raises(esp.EnrichedPartitionsError):
        _verified_entry(d, owners=owners, grants=restricted)
    # (c) The two owner declarations swapped between the targets
    #     refuse content-free before either payload is admitted.
    swapped = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, hc[2],
                             hc[1].plan_bytes, hc[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, ha[2],
                             ha[1].plan_bytes, ha[0]),
    )
    with pytest.raises(esp.EnrichedPartitionsError):
        _verified_entry(d, owners=swapped)
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (ha, hc):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == \
            pre_evidence[h[2]]


def test_verified_partition_row_and_wire_refusals(dual):  # noqa: F811
    """An unrelated stored position, an altered subset, the raw
    row-map kind over the enriched gate and an unknown partition each
    refuse content-free on the verified entry as on the offline one,
    with no new transport."""
    d = dual
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    rows = [dataclasses.replace(d["wire_rows"][0], batch_row=0),
            dataclasses.replace(d["wire_rows"][1], batch_row=1)]
    with pytest.raises(esp.EnrichedPartitionsError):
        _verified_entry(d, map_bytes=canonical_map(d["header"], rows))
    rows = [dataclasses.replace(d["wire_rows"][0], rendered_sha256="f" * 64),
            d["wire_rows"][1]]
    with pytest.raises(esp.EnrichedPartitionsError):
        _verified_entry(d, map_bytes=canonical_map(d["header"], rows))
    with pytest.raises(esp.EnrichedPartitionsError):
        _verified_entry(d, map_bytes=canonical_map(d["header"],
                                                   d["wire_rows"],
                                                   kind=rrs._RAW_KIND))
    with pytest.raises(esp.EnrichedPartitionsError):
        _verified_entry(d, partition="sha256:" + "f" * 64)
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == \
            pre_evidence[h[2]]
