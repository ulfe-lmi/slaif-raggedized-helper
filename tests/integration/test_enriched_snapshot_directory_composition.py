"""Directory-level enriched snapshot reopen over the frozen whole-file
admission path (PAR-011-ENRICHED-DIRECTORY-REOPEN-A).

The fixed private enriched directory entry
(``raw_snapshot_directory.load_enriched_directory``) reads the exact
immutable enriched snapshot directory from a private local store and
verifies it through the actual enriched whole-file entry with the
explicit trusted in-process owner declarations, releasing through the
same private gated load (the same resource cleanup gate) as the raw
reader:

- one genuine deterministic reopen: the exact immutable on-disk files
  of the two-document dual fixture admit with byte-equivalent results
  on repetition, the actual COMPLETE owner and the supplied bytes
  match, the result carries the actual whole-file proof (checked
  ordered owner and citation evidence) and the read performs no new
  annotation, tokenizer start, selection or publication with the
  original, derived and journal evidence byte-unchanged;
- both cross-family calls refuse: the raw entry over the genuine
  enriched on-disk snapshot and the enriched entry over a genuine
  raw-family on-disk snapshot, each at the in-source family core
  parser, never a request or manifest choice;
- a coherent file mismatch (descriptor bytes and digest recomputed
  over the forged lexical bytes) passes structural directory
  admission and the fresh source rebuild but is detected by the
  actual whole-file composition at the correspondence boundary, with
  the journals and derived inventory byte-unchanged;
- a missing current owner refuses on the fixed existing-COMPLETE
  route without initializing the journal.

The existing raw directory suite, the raw result and the unit
gated-load controls stay compatible on the changed tree.  All
synthetic and offline: the fixture's owned 127.0.0.1 loopback and
cached synthetic native fixture are the only execution; the entry
under test starts no worker, publishes nothing and issues no new
annotation transport.  No directory publication, pointer update,
catalog, query entry, model or hardware is added.  DHA NONE.
"""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_files_composition import whole  # noqa: F401, E402
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _durable_evidence,
    _forbidden_session,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _durable,
    _owners,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    _counts,
    digest,
    dual,  # noqa: F401
)
from test_raw_snapshot_files_composition import rehash  # noqa: E402
from test_raw_snapshot_rows import enc  # noqa: E402

from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import raw_snapshot_directory as directory  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_files as files  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_manifest as manifest  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_rows as rrs  # noqa: E402


@pytest.fixture(autouse=True)
def restore_owned_directories(tmp_path):
    yield
    for current, dirs, _ in os.walk(tmp_path, topdown=True, followlinks=False):
        os.chmod(current, 0o700)
        for name in dirs:
            path = os.path.join(current, name)
            if not os.path.islink(path):
                os.chmod(path, 0o700)


def materialize(tmp_path, name, core_bytes, payloads):
    root = tmp_path / name
    target = root / "snapshots" / hashlib.sha256(core_bytes).hexdigest()
    target.mkdir(parents=True)
    (target / ".core.json").write_bytes(core_bytes)
    for path, data in payloads:
        file = target / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)
    for path in target.rglob("*"):
        path.chmod(0o500 if path.is_dir() else 0o400)
    target.chmod(0o500)
    root.chmod(0o700)
    (root / "snapshots").chmod(0o700)
    return root, target, "sha256:" + target.name


def call(d, root, snapshot_id, owners=None):
    return directory.load_enriched_directory(
        d["store"],
        d["derived"],
        str(root),
        snapshot_id,
        owners=_owners(d) if owners is None else owners,
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def test_enriched_directory_reopens_deterministically(whole, tmp_path, monkeypatch):  # noqa: F811
    """The genuine COMPLETE dual rows reopen from the exact immutable
    on-disk files through the fixed private enriched directory entry:
    the result equals the actual enriched whole-file entry on the
    same bytes, repeats deterministically, carries the checked
    ordered owner and citation evidence, and the read performs no new
    annotation, tokenizer start, selection or publication with the
    original, derived and journal evidence byte-unchanged."""
    d = whole["d"]
    reached = _forbidden_session(monkeypatch)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    core_bytes = enc(whole["core"])
    root, _, snapshot_id = materialize(
        tmp_path, "private-enriched", core_bytes, list(whole["supplied"])
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden)
    with monkeypatch.context() as patch:
        patch.setattr(os, "write", forbidden)
        result = call(d, root, snapshot_id)
    assert not reached
    assert result == files.validate_enriched_files(
        d["store"],
        d["derived"],
        core_bytes,
        whole["supplied"],
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    assert result.snapshot_id == snapshot_id
    assert result.membership.membership_bytes == whole["payloads"]["members"]
    assert result.membership.references == whole["references"]
    assert len(result.partitions) == 1
    part = result.partitions[0]
    subset = rrs._enriched_subset(d["map_bytes"], d["partition"])
    assert part.row_map_sha256 == subset.subset_sha256
    assert part.dense.container_bytes == whole["payloads"]["z/dense"]
    assert part.lexical_bytes == whole["payloads"]["z/terms"]
    assert part.lexical_sha256 == digest(part.lexical_bytes)
    names = {d["targets"][name].chunk_id: name for name in ("a", "c")}
    for row, evidence in zip(part.rows, part.owner_evidence):
        handle = d["handles"][names[row.chunk_id]]
        assert evidence.job_id == handle[1].job_id
        assert evidence.plan_sha256 == digest(handle[1].plan_bytes)
        assert (
            evidence.accepted_member_sha256 == whole["refs"][names[row.chunk_id]].annotation_digest
        )
    assert part.bound_rows[0].scope_bytes != part.bound_rows[1].scope_bytes
    assert {json.loads(b.source_bytes)["logical_id"] for b in part.bound_rows} == {"a", "c"}
    again = call(d, root, snapshot_id)
    assert again == result
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_raw_entry_refuses_enriched_directory(whole, tmp_path):  # noqa: F811
    """The raw entry over the genuine enriched on-disk snapshot
    refuses with the content-free directory error at the in-source
    family core parser: the on-disk core is a genuine enriched-family
    core (admitted by the enriched core parser) and the raw core
    parser never reinterprets it, whatever trusted stores the caller
    holds."""
    d = whole["d"]
    core_bytes = enc(whole["core"])
    assert type(manifest._parse_enriched(core_bytes)) is manifest.EnrichedSnapshotManifest
    with pytest.raises(manifest.ManifestError):
        manifest.parse(core_bytes)
    root, _, snapshot_id = materialize(
        tmp_path, "private-enriched", core_bytes, list(whole["supplied"])
    )
    with pytest.raises(directory.DirectoryError):
        directory.load_directory(d["store"], d["derived"], str(root), snapshot_id)


def test_enriched_entry_refuses_raw_directory(whole, tmp_path):  # noqa: F811
    """The enriched entry over a raw-family on-disk snapshot refuses
    with the content-free directory error at the in-source family core
    parser: the on-disk core is a genuine raw-family core (admitted
    by the raw core parser) over the same file set, family-gated from
    the same coherent enriched manifest, and the enriched core parser
    never reinterprets it, whatever trusted stores and owner
    declarations the caller holds."""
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
    wire = enc(raw_core)
    assert type(manifest.parse(wire)) is manifest.RawSnapshotManifest
    with pytest.raises(manifest.ManifestError):
        manifest._parse_enriched(wire)
    root, _, snapshot_id = materialize(tmp_path, "private-raw", wire, list(whole["supplied"]))
    with pytest.raises(directory.DirectoryError):
        call(d, root, snapshot_id)


def test_coherent_file_mismatch_refused_at_correspondence(whole, tmp_path, monkeypatch):  # noqa: F811
    """A coherent file mismatch (the descriptor bytes and digest
    recomputed over the forged lexical bytes) passes structural
    directory admission and the fresh source rebuild, but the actual
    whole-file composition detects it where the rebuilt projection
    must equal the supplied file, with the journals and derived
    inventory byte-unchanged and no tokenizer start or new transport."""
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
    root, _, snapshot_id = materialize(tmp_path, "private-enriched", core_bytes, list(supplied))
    with pytest.raises(directory.DirectoryError):
        call(d, root, snapshot_id)
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_missing_current_owner_refuses_without_initializing(whole, tmp_path, monkeypatch):  # noqa: F811
    """A missing journal directory for the current owner refuses on
    the fixed existing-COMPLETE route without initializing it, with
    the genuine journals and the derived inventory byte-unchanged
    and no tokenizer start or new transport."""
    d = whole["d"]
    reached = _forbidden_session(monkeypatch)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    root, _, snapshot_id = materialize(
        tmp_path, "private-enriched", enc(whole["core"]), list(whole["supplied"])
    )
    absent = tmp_path / "absent-directory-journal"
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    owners = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent, ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2], hc[1].plan_bytes, hc[0]),
    )
    with pytest.raises(directory.DirectoryError):
        call(d, root, snapshot_id, owners=owners)
    assert not absent.exists()
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (ha, hc):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]
