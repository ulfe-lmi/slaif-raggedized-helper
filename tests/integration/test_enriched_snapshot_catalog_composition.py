"""Catalog over the actual owned enriched snapshot and original/derived stores.

The fixed private enriched catalog entry
(``raw_snapshot_catalog.load_enriched_catalog``) materializes a bounded,
original-backed enriched catalog from the actual enriched directory reader
and the live COMPLETE-owner evidence:

- one genuine deterministic materialization: two same-partition rows from
  different original scopes, the exact retained vectors, lexical terms and
  citation bytes, the deterministic catalog identity and a fresh directory
  reopen that matches before release, with no new annotation, tokenizer
  start, selection or publication and byte-unchanged durable evidence;
- an explicitly represented original with no row is retained in the
  selected original revisions and dependencies but contributes no catalog
  row;
- the retained vector, rendered and term evidence are charged to the shared
  bounded budget;
- a source or current-owner refusal, a coherent file mismatch, a deadline
  breach and cross-family calls all refuse with no catalog and leave the
  durable evidence unchanged;
- the entry boundary refuses malformed stores, paths, ids, deadline and the
  owner/reader/policy parameters before any loader access.

All synthetic and offline: the owned loopback and cached synthetic native
fixture are the only execution.  No publication, pointer, query dispatch,
model or hardware is added.  DHA NONE.
"""

from dataclasses import FrozenInstanceError
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import GRANTS_OK, TEMPLATE_ID  # noqa: E402
from test_enriched_snapshot_file_builder_composition import _third_original  # noqa: E402
from test_enriched_snapshot_files_composition import core_for, whole  # noqa: F401, E402
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _durable_evidence,
    _forbidden_session,
)
from test_enriched_verified_partition_composition import _durable, _owners  # noqa: E402
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DEFINITION_FINGERPRINT,
    SPACE_ID,
    _counts,
    digest,
    dual,  # noqa: F401
)
from test_raw_snapshot_directory_composition import (  # noqa: F401, E402
    materialize,
    restore_owned_directories,
)
from test_raw_snapshot_files_composition import rehash  # noqa: E402
from test_raw_snapshot_rows import enc  # noqa: E402

from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import enriched_snapshot_partitions as esp  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_catalog as catalog  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_directory as directory  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_lexical as rsl  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_manifest as manifest  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_membership as m  # noqa: E402


def call(d, root, snapshot_id, owners=None, **overrides):
    kwargs = dict(
        owners=_owners(d) if owners is None else owners,
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    kwargs.update(overrides)
    return catalog.load_enriched_catalog(d["store"], d["derived"], str(root), snapshot_id, **kwargs)


def test_enriched_catalog_materializes_deterministically(whole, tmp_path, monkeypatch):  # noqa: F811
    d = whole["d"]
    reached = _forbidden_session(monkeypatch)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    retained = []
    original_retain = catalog._Budget.retain

    def observe(self, data):
        retained.append(data)
        return original_retain(self, data)

    monkeypatch.setattr(catalog._Budget, "retain", observe)

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden)
    core_bytes = enc(whole["core"])
    root, _, snapshot_id = materialize(tmp_path, core_bytes, list(whole["supplied"]))
    with monkeypatch.context() as patch:
        patch.setattr(os, "write", forbidden)
        result = call(d, root, snapshot_id)
    assert not reached
    assert type(result) is catalog.EnrichedCatalog
    assert all(type(row) is catalog.CatalogRow for row in result.rows)
    assert result.snapshot_id == snapshot_id
    assert result.core_bytes == core_bytes
    assert result.row_map_bytes == d["map_bytes"]
    assert result.membership_bytes == whole["payloads"]["members"]
    assert len(result.rows) == 2
    assert len(result.revisions) == 2 and len(result.dependencies) == 2
    # The reversed stored layout: batch position is independent of wire order.
    assert d["matrix"][0].tobytes() == d["vectors"][1].tobytes()
    assert d["matrix"][1].tobytes() == d["vectors"][0].tobytes()
    names = {d["targets"][name].chunk_id: name for name in ("a", "c")}
    record = rsl._record(whole["payloads"]["z/terms"], rsl._ENRICHED_KIND)
    for row in result.rows:
        declaration = json.loads(row.declaration_bytes)
        name = names[json.loads(row.chunk_bytes)["chunk_id"]]
        pr = declaration["partition_row"]
        assert row.vector_bytes == d["matrix"][d["wire_rows"][pr].batch_row].tobytes()
        assert row.rendered_bytes == whole["refs"][name].text.encode("utf-8")
        assert row.representation_id == declaration["representation_id"]
        assert row.terms == tuple(
            (t.text, t.start, t.end, t.derivation) for t in record.rows[pr].terms
        )
    assert json.loads(result.rows[0].scope_bytes) != json.loads(result.rows[1].scope_bytes)
    assert {json.loads(row.source_bytes)["logical_id"] for row in result.rows} == {"a", "c"}
    for row in result.rows:
        assert row.vector_bytes in retained
    assert result == call(d, root, snapshot_id)
    identity = dict(
        version=1,
        snapshot_id=snapshot_id,
        core=digest(result.core_bytes),
        row_map=digest(result.row_map_bytes),
        membership=digest(result.membership_bytes),
        revisions=[digest(x) for x in result.revisions],
        dependencies=[digest(x) for x in result.dependencies],
        blocks=[digest(x) for x in result.blocks],
        rows=[
            [
                digest(r.declaration_bytes),
                digest(r.chunk_bytes),
                digest(r.source_bytes),
                digest(r.scope_bytes),
                digest(r.rendered_bytes),
                r.representation_id,
                digest(r.vector_bytes),
                r.terms,
            ]
            for r in result.rows
        ],
    )
    encoded = json.dumps(
        identity, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    assert result.catalog_id == "sha256:" + digest(encoded)
    assert result.catalog_id.encode("utf-8") in retained
    with pytest.raises(FrozenInstanceError):
        result.catalog_id = "x"
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_zero_row_original_is_retained(whole, tmp_path):  # noqa: F811
    d = whole["d"]
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    ids = tuple(sorted({r.bundle_container_id for r in d["wire_rows"]} | {bundle_e_id}))
    member = m._build_enriched(
        d["store"], d["derived"], d["map_bytes"], ids, (), whole["references"]
    )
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
    supplied = tuple(sorted(payloads.items()))
    root, _, snapshot_id = materialize(tmp_path, enc(core), list(supplied))
    result = call(d, root, snapshot_id)
    assert len(result.rows) == 2
    assert {json.loads(r.declaration_bytes)["ordinal"] for r in result.rows} == {0, 1}
    assert rev_e.revision_id in {json.loads(r)["revision_id"] for r in result.revisions}
    assert len(result.revisions) >= 3 and len(result.dependencies) >= 3
    assert result.membership_bytes == member.membership_bytes


def test_original_changed_at_return(whole, tmp_path, monkeypatch):  # noqa: F811
    d = whole["d"]
    loader = directory.load_enriched_directory
    blob = next((d["store"].root / "blobs").iterdir())
    saved = blob.read_bytes()
    calls = 0

    def change(*args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            blob.write_bytes(b"corrupt")
        return loader(*args, **kwargs)

    monkeypatch.setattr(directory, "load_enriched_directory", change)
    root, _, snapshot_id = materialize(tmp_path, enc(whole["core"]), list(whole["supplied"]))
    try:
        with pytest.raises(catalog.CatalogError):
            call(d, root, snapshot_id)
        assert calls == 2
    finally:
        blob.write_bytes(saved)
    assert hashlib.sha256(blob.read_bytes()).digest() == hashlib.sha256(saved).digest()


def test_deadline_after_actual_loader(whole, tmp_path, monkeypatch):  # noqa: F811
    d = whole["d"]
    loader = directory.load_enriched_directory
    original_clock = catalog.time.monotonic
    clock = [original_clock()]

    def delayed(*args, **kwargs):
        result = loader(*args, **kwargs)
        clock[0] += 2
        return result

    monkeypatch.setattr(catalog.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(directory, "load_enriched_directory", delayed)
    root, _, snapshot_id = materialize(tmp_path, enc(whole["core"]), list(whole["supplied"]))
    with pytest.raises(catalog.CatalogError):
        call(d, root, snapshot_id, deadline_ms=1000)


def test_coherent_file_mismatch_refused(whole, tmp_path, monkeypatch):  # noqa: F811
    d = whole["d"]
    reached = _forbidden_session(monkeypatch)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    payloads = dict(whole["payloads"])
    terms = json.loads(payloads["z/terms"])
    terms["rows"][0]["terms"][0]["text"] = "forged"
    payloads["z/terms"] = enc(terms)
    supplied = tuple(sorted(payloads.items()))
    core_bytes = rehash(whole["core"], supplied)
    root, _, snapshot_id = materialize(tmp_path, core_bytes, list(supplied))
    with pytest.raises(catalog.CatalogError):
        call(d, root, snapshot_id)
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_missing_current_owner_refuses(whole, tmp_path, monkeypatch):  # noqa: F811
    d = whole["d"]
    reached = _forbidden_session(monkeypatch)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    root, _, snapshot_id = materialize(tmp_path, enc(whole["core"]), list(whole["supplied"]))
    absent = tmp_path / "absent-directory-journal"
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    owners = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent, ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2], hc[1].plan_bytes, hc[0]),
    )
    with pytest.raises(catalog.CatalogError):
        call(d, root, snapshot_id, owners=owners)
    assert not absent.exists()
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (ha, hc):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_cross_family_refusal(whole, tmp_path):  # noqa: F811
    d = whole["d"]
    core_bytes = enc(whole["core"])
    assert type(manifest._parse_enriched(core_bytes)) is manifest.EnrichedSnapshotManifest
    root, _, snapshot_id = materialize(tmp_path, core_bytes, list(whole["supplied"]))
    with pytest.raises(catalog.CatalogError):
        catalog.load_catalog(d["store"], d["derived"], str(root), snapshot_id)
    raw_core = json.loads(core_bytes)
    raw_core["kind"] = "slaif-raw-snapshot-core-v1"
    raw_core["representation"] = "raw"
    raw_schemas = {
        "row_map": "slaif-raw-row-map-v1",
        "source_membership": "slaif-raw-source-membership-v1",
        "lexical_terms": "slaif-raw-lexical-terms-v1",
    }
    for f in raw_core["files"]:
        f["schema"] = raw_schemas.get(f["role"], f["schema"])
    wire = enc(raw_core)
    assert type(manifest.parse(wire)) is manifest.RawSnapshotManifest
    root2, _, sid2 = materialize(tmp_path, wire, list(whole["supplied"]))
    with pytest.raises(catalog.CatalogError):
        call(d, root2, sid2)


def test_preflight_rejections_before_loader(whole, tmp_path, monkeypatch):  # noqa: F811
    d = whole["d"]
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("loader called")

    monkeypatch.setattr(directory, "load_enriched_directory", forbidden)
    root = str(tmp_path)
    sid = "sha256:" + "0" * 64
    kw = dict(
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    with pytest.raises(catalog.CatalogError):
        catalog.load_enriched_catalog(None, None, root, sid, **kw)
    with pytest.raises(catalog.CatalogError):
        catalog.load_enriched_catalog(d["store"], d["derived"], "/a/../b", sid, **kw)
    with pytest.raises(catalog.CatalogError):
        catalog.load_enriched_catalog(d["store"], d["derived"], root, "0" * 64, **kw)
    for deadline in (120001, True):
        with pytest.raises(catalog.CatalogError):
            catalog.load_enriched_catalog(
                d["store"], d["derived"], root, sid, deadline_ms=deadline, **kw
            )
    for owners in (None, (), ("x",)):
        with pytest.raises(catalog.CatalogError):
            catalog.load_enriched_catalog(
                d["store"],
                d["derived"],
                root,
                sid,
                restrictions=None,
                owners=owners,
                grants=GRANTS_OK,
                template_id=TEMPLATE_ID,
                policy=v2.POLICY,
                policy_observation=lambda: v2.POLICY,
            )
    with pytest.raises(catalog.CatalogError):
        catalog.load_enriched_catalog(
            d["store"],
            d["derived"],
            root,
            sid,
            restrictions=None,
            owners=_owners(d),
            grants=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
        )
    with pytest.raises(catalog.CatalogError):
        catalog.load_enriched_catalog(
            d["store"],
            d["derived"],
            root,
            sid,
            restrictions=None,
            owners=_owners(d),
            grants=GRANTS_OK,
            template_id="",
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
        )
    with pytest.raises(catalog.CatalogError):
        catalog.load_enriched_catalog(
            d["store"],
            d["derived"],
            root,
            sid,
            restrictions=None,
            owners=_owners(d),
            grants=GRANTS_OK,
            template_id=TEMPLATE_ID,
            policy="sha256:" + "0" * 63,
            policy_observation=lambda: v2.POLICY,
        )
    with pytest.raises(catalog.CatalogError):
        catalog.load_enriched_catalog(
            d["store"],
            d["derived"],
            root,
            sid,
            restrictions=None,
            owners=_owners(d),
            grants=GRANTS_OK,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            runtime="x",
            policy_observation=lambda: v2.POLICY,
        )
    with pytest.raises(catalog.CatalogError):
        catalog.load_enriched_catalog(
            d["store"],
            d["derived"],
            root,
            sid,
            restrictions=None,
            owners=_owners(d),
            grants=GRANTS_OK,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation="x",
        )
    assert calls == []
