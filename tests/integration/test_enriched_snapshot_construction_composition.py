"""Composition of the final immutable enriched snapshot from a genuine
stored batch (PAR-011-ENRICHED-CONSTRUCTION-COMPOSITION-A).

The fixed enriched construction entry
(``raw_snapshot_construction.build_publish_enriched_data``) composes
the existing admitted enriched stored-batch row map, the existing
enriched staged file builder and the exact final immutable
publication through one bounded private seam, reusing the
established bounded admission, the shared remaining deadline and the
content-free construction error handling of the raw entry:

- one genuine stored-batch construction over two originals in one
  partition with their actual verified annotation owners, plus one
  explicitly selected original without an enriched row: the real
  composed entry, the emitted row and source identities in the exact
  validated final core, the exact final directory on disk with the
  immutable modes and the staged payloads, the staged candidate
  identity bound to its distinct final core, the returned final
  snapshot identity freshly reopened by the fixed enriched directory
  reader, and an identical reuse of the exact final directory with
  the owner records byte-unchanged;
- a mismatched group (the whole dual batch paired with only one of
  the owning original bundles), a stale or missing current owner and
  an invalid query declaration each refuse before any snapshot
  namespace change, with no tokenizer start and unaltered durable
  accepted evidence;
- the real candidate publication-may-exist outcome is propagated
  through the enriched refusal carrier and distinguishable: the
  actual whole-file gate refusal of the staged candidate inside the
  publisher, before the no-replace rename, reports the exact final
  candidate identity with publication_may_exist false and no snapshot
  namespace change, while a synthetic directory flush failure after
  the rename, scoped to the snapshot transaction descriptor, reports
  the same exact final candidate with publication_may_exist true and
  the final directory present with the exact final core.

The entry publishes the final enriched snapshot variant for the
separate expected-generation selection step and never performs that
selection; the current raw construction and selection path and the
existing frozen raw construction tests stay intact.  All synthetic
and offline: the fixture's owned 127.0.0.1 loopback and cached
synthetic native fixture are the only execution; no new GPU start,
no annotation dispatch, no model, tokenization transport, pointer
selection, pin, query or external service is involved.  DHA NONE.
Baseline NOT_RUN.
"""

import errno
import hashlib
import json
import os
import stat
import subprocess
import sys
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    _ids,
    _third_original,
    _build,
    econtext,
)
from test_enriched_stored_row_map_composition import (  # noqa: E402
    dual_groups,
    enriched_declaration,
)
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _durable_evidence,
    _forbidden_session,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _durable,
    _owners,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DEFINITION_FINGERPRINT,
    SPACE_ID,
    _counts,
    dual,  # noqa: F401
)
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401, E402
from test_raw_snapshot_rows import enc  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_construction as construction,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_directory as reader,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_files as files,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_manifest as manifest,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_publication as publication,
)
from slaif_raggedized_helper import raw_snapshot_rows as rrs  # noqa: E402


def final_core_of(staged_core_bytes):
    obj = json.loads(staged_core_bytes)
    obj["validation"] = {
        "state": "passed",
        "validator_fingerprint": publication.ENRICHED_VERIFICATION_FINGERPRINT,
    }
    return enc(obj)


def stable_stat(item):
    st = item.stat() if hasattr(item, "stat") else item
    return st.st_ino, st.st_mode, st.st_mtime_ns, st.st_ctime_ns


def compose(d, root, ids, groups=None, query=None, **overrides):
    kwargs = dict(
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    kwargs.update(overrides)
    return construction.build_publish_enriched_data(
        d["store"],
        d["derived"],
        str(root),
        enriched_declaration(d),
        dual_groups(d) if groups is None else groups,
        ids,
        econtext() if query is None else query,
        (),
        **kwargs,
    )


def test_composed_entry_publishes_final_directory(dual, tmp_path, monkeypatch):  # noqa: F811
    """One genuine stored-batch composition over the two owned rows
    and the explicitly selected original without a row: the real
    composed entry emits the exact final core and payloads, the
    staged candidate identity binds to its distinct final core, the
    returned final snapshot identity is the one the fixed enriched
    directory reader freshly reopens, the exact final directory is
    reused byte-stably with the owner records unchanged, and no new
    annotation, tokenizer start, GPU start or selection occurs."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden)
    result = compose(d, root, ids)
    assert not reached
    # The independently assembled staged candidate: the exact final
    # core and identity the composed entry must produce.
    staged = _build(d, ids)
    final_core = final_core_of(staged.core_bytes)
    final_id = "sha256:" + hashlib.sha256(final_core).hexdigest()
    assert final_id != staged.candidate_id
    assert result.snapshot_id == final_id
    assert (result.row_count, result.partition_count, result.source_count) == (2, 1, 3)
    assert (result.execution_origin, result.qualification, result.state) == (
        "VERIFIED_EXISTING_COMPLETE",
        "NOT_QUALIFIED",
        "PUBLISHED_DATA",
    )
    with pytest.raises(FrozenInstanceError):
        result.row_count = 3
    # The emitted row and source identities in the exact validated
    # final core, including the explicit original-only member.
    core_obj = json.loads(final_core)
    assert core_obj["sources"]["active_revisions"] == sorted(
        (
            d["journeys"]["a"]["rev_a"].revision_id,
            d["journeys"]["c"]["rev_a"].revision_id,
            rev_e.revision_id,
        )
    )
    assert core_obj["row_count"] == 2
    subset = rrs._enriched_subset(d["map_bytes"], d["partition"])
    assert core_obj["partitions"] == [
        dict(
            partition_id=d["partition"],
            row_count=2,
            row_map_sha256=subset.subset_sha256,
            dense_path="z/0dense",
            lexical_path="z/0terms",
        )
    ]
    assert json.loads(final_core)["validation"] == {
        "state": "passed",
        "validator_fingerprint": publication.ENRICHED_VERIFICATION_FINGERPRINT,
    }
    # The staged candidate identity bound to its distinct final core:
    # the exact same descriptors, source and representation
    # declarations; only the validation field differs, and each core
    # identity derives from its exact bytes.
    staged_manifest = manifest._parse_enriched(staged.core_bytes)
    final_manifest = manifest._parse_enriched(final_core)
    assert staged_manifest.snapshot_id == staged.candidate_id
    assert final_manifest.snapshot_id == final_id
    assert (
        final_manifest.files,
        final_manifest.partitions,
        final_manifest.active_revisions,
        final_manifest.withdrawn_revisions,
    ) == (
        staged_manifest.files,
        staged_manifest.partitions,
        staged_manifest.active_revisions,
        staged_manifest.withdrawn_revisions,
    )
    # The exact validated final directory on disk with the immutable
    # modes and the staged payloads.
    target = root / "snapshots" / final_id[7:]
    assert target.stat().st_mode & 0o777 == 0o500
    assert (target / ".core.json").read_bytes() == final_core
    assert (target / ".core.json").stat().st_mode & 0o777 == 0o400
    for path, blob in staged.files:
        assert (target / path).read_bytes() == blob
        assert (target / path).stat().st_mode & 0o777 == 0o400
    members = json.loads((target / "members").read_bytes())
    assert members["kind"] == "slaif-enriched-source-membership-v1"
    assert {e["bundle_container_id"] for e in members["entries"]} == set(ids)
    entry_e = next(e for e in members["entries"] if e["revision_id"] == rev_e.revision_id)
    assert entry_e["ordinals"] == []
    assert len(members["owner_references"]) == 2
    # The returned final snapshot identity is the one the fixed
    # enriched directory reader can freshly reopen, matching the
    # verified prepublication evidence.
    expected = files.validate_enriched_files(
        d["store"],
        d["derived"],
        staged.core_bytes,
        staged.files,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    assert expected.snapshot_id == staged.candidate_id
    reopened = reader.load_enriched_directory(
        d["store"],
        d["derived"],
        str(root),
        final_id,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    assert reopened.snapshot_id == final_id
    assert reopened.core_bytes == final_core
    assert (reopened.row_map, reopened.membership, reopened.partitions) == (
        expected.row_map,
        expected.membership,
        expected.partitions,
    )
    # Byte-stable reuse of the exact final directory with the owner
    # records unchanged and no new inference or publication.
    before = target.stat()
    second = compose(d, root, ids)
    assert second == result
    assert stable_stat(target) == stable_stat(before)
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]
    assert not reached


def test_mismatched_group_refuses_before_namespace(dual, tmp_path, monkeypatch):  # noqa: F811
    """The whole dual batch paired with only one of the owning
    original bundles refuses at the stored-batch stage, before any
    snapshot namespace change, with no tokenizer start."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    _, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    bundle_ids = {row.bundle_container_id for row in d["wire_rows"]}
    other = next(b for b in bundle_ids if b != d["wire_rows"][0].bundle_container_id)
    with pytest.raises(construction.ConstructionError) as exc:
        compose(d, root, ids, groups=((other, d["batch_id"]),))
    assert type(exc.value) is construction.EnrichedConstructionError
    assert exc.value.stage == "rowmap"
    assert exc.value.candidate_snapshot_id is None
    assert not exc.value.publication_attempted
    assert not exc.value.selection_attempted
    assert not exc.value.publication_may_exist
    assert not reached
    assert list(root.iterdir()) == []


def test_stale_or_missing_owner_refuses_before_namespace(dual, tmp_path, monkeypatch):  # noqa: F811
    """A stale current policy observation and a missing journal
    directory for the current owner each refuse on the fixed
    existing-COMPLETE route before any snapshot namespace change,
    with no tokenizer start and unaltered durable accepted
    evidence."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    _, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    with pytest.raises(construction.ConstructionError) as stale:
        compose(d, root, ids, policy_observation=lambda: v2.POLICY_OTHER)
    assert type(stale.value) is construction.EnrichedConstructionError
    assert stale.value.stage == "files"
    assert stale.value.candidate_snapshot_id is None
    assert not stale.value.publication_attempted
    assert not stale.value.selection_attempted
    assert not stale.value.publication_may_exist
    assert list(root.iterdir()) == []
    absent = tmp_path / "absent-construction-journal"
    ha = d["handles"]["a"]
    missing = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent, ha[1].plan_bytes, ha[0]),
        *tuple(o for o in _owners(d) if o.chunk_id != d["targets"]["a"].chunk_id),
    )
    with pytest.raises(construction.ConstructionError) as gone:
        compose(d, root, ids, owners=missing)
    assert type(gone.value) is construction.EnrichedConstructionError
    assert gone.value.stage == "files"
    assert gone.value.candidate_snapshot_id is None
    assert not gone.value.publication_attempted
    assert not gone.value.selection_attempted
    assert not gone.value.publication_may_exist
    assert not absent.exists()
    assert not reached
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]
    assert list(root.iterdir()) == []


def test_invalid_query_declaration_refuses_before_namespace(dual, tmp_path):  # noqa: F811
    """The raw kind over the enriched gate, a displaced space or
    definition identity, a missing fingerprint and a non-canonical or
    over-keyed carrier each refuse before any snapshot namespace
    change."""
    d = dual
    _, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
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
        with pytest.raises(construction.ConstructionError) as exc:
            compose(d, root, ids, query=query)
        assert type(exc.value) is construction.EnrichedConstructionError
        assert exc.value.stage == "files"
        assert exc.value.candidate_snapshot_id is None
        assert not exc.value.publication_attempted
        assert not exc.value.selection_attempted
        assert not exc.value.publication_may_exist
        assert list(root.iterdir()) == []


def test_staged_refusal_before_rename_reports_distinct_outcome(dual, tmp_path, monkeypatch):  # noqa: F811
    """The actual whole-file gate refusal of the staged candidate
    inside the publisher, before the no-replace rename, propagates the
    real distinguishable outcome: the exact final candidate identity
    with publication_may_exist false and no snapshot namespace
    change.  The gate is the publisher's own first verification step;
    the staged builder path never invokes it, so the refusal is
    scoped to the publisher stage."""
    d = dual
    _, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    staged = _build(d, ids)
    final_core = final_core_of(staged.core_bytes)
    final_id = "sha256:" + hashlib.sha256(final_core).hexdigest()
    root = tmp_path / "private"
    root.mkdir(mode=0o700)

    def gate_refuses(*args, **kwargs):
        raise files.SnapshotFilesError("snapshot files refused")

    monkeypatch.setattr(files, "validate_enriched_files", gate_refuses)
    with pytest.raises(construction.ConstructionError) as exc:
        compose(d, root, ids)
    assert type(exc.value) is construction.EnrichedConstructionError
    assert exc.value.stage == "publication"
    assert exc.value.publication_attempted
    assert not exc.value.publication_may_exist
    assert not exc.value.selection_attempted
    assert exc.value.candidate_snapshot_id == final_id
    assert list(root.iterdir()) == []


def test_flush_failure_after_rename_keeps_truthful_outcome(dual, tmp_path, monkeypatch):  # noqa: F811
    """A synthetic directory flush failure after the no-replace
    rename, scoped to the snapshot transaction descriptor, keeps the
    truthful candidate publication-may-exist outcome through the
    composed entry: the bounded stage, the real candidate final
    identity with publication_may_exist true and the final directory
    present with the exact final core - the distinguishable outcome
    from the pre-rename refusal."""
    d = dual
    _, bundle_e_id = _third_original(d, tmp_path)
    ids = _ids(d, bundle_e_id)
    staged = _build(d, ids)
    final_core = final_core_of(staged.core_bytes)
    final_id = "sha256:" + hashlib.sha256(final_core).hexdigest()
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    snaps = root / "snapshots"
    snaps.mkdir(mode=0o700)
    snaps_ino = snaps.stat().st_ino
    real_rename = publication._rename_noreplace
    real_fsync = os.fsync
    renamed = []

    def rename_then_mark(parent, old, new):
        real_rename(parent, old, new)
        renamed.append(True)

    def flush_scoped(fd):
        st = os.fstat(fd)
        if renamed and stat.S_ISDIR(st.st_mode) and st.st_ino == snaps_ino:
            raise OSError(errno.EIO, "snapshot directory flush refused")
        return real_fsync(fd)

    monkeypatch.setattr(publication, "_rename_noreplace", rename_then_mark)
    monkeypatch.setattr(os, "fsync", flush_scoped)
    with pytest.raises(construction.ConstructionError) as exc:
        compose(d, root, ids)
    assert type(exc.value) is construction.EnrichedConstructionError
    assert exc.value.stage == "publication"
    assert exc.value.publication_attempted
    assert exc.value.publication_may_exist
    assert not exc.value.selection_attempted
    assert exc.value.candidate_snapshot_id == final_id
    assert (root / "snapshots" / final_id[7:]).is_dir()
    assert (root / "snapshots" / final_id[7:] / ".core.json").read_bytes() == final_core
