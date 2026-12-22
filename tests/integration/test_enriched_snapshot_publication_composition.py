"""Publication of the final immutable enriched snapshot directory from a
genuine staged candidate (PAR-011-ENRICHED-IMMUTABLE-PUBLICATION-A).

The fixed private enriched publication entry
(``raw_snapshot_publication.publish_enriched_directory``) accepts only
the canonical enriched staged core with validation state unproven and
a null validator fingerprint - checked before any live owner
verification - establishes the fresh original, owner, ordered
projection and file evidence with the actual enriched whole-file gate
before any snapshot namespace mutation, derives the canonical final
core (the exact same descriptors, source and representation
declarations, the explicitly versioned enriched verification-policy
fingerprint in passed state, any synthetic or unqualified runtime
declaration unchanged) and its distinct final snapshot ID, and
publishes or reuses only that exact final directory through the one
shared private filesystem transaction:

- one genuine construction from the actual staged builder output: the
  exact final core and payloads on disk, a genuine fresh immutable
  directory reopen with live COMPLETE owners, the checked result equal
  to the verified prepublication evidence with the explicit core
  identity correspondence, a byte-stable reuse of the exact final
  directory, and no new annotation, tokenizer start or current
  selection with the journal, original and derived evidence
  byte-unchanged;
- a descriptor-correct correspondence mismatch (descriptor bytes and
  digest recomputed over forged lexical bytes) and a missing current
  owner each refuse before any snapshot namespace change;
- a structurally valid but already-passed stage and malformed bytes
  each refuse with the content-free PublicationError, no owner
  evidence call and no snapshot namespace change;
- an owned synthetic transaction failure after the no-replace rename
  keeps the truthful publication-may-exist outcome with the final
  directory present and the error naming the exact final identity.

The existing raw publication transaction and its entry, byte
identities, return and failure behavior stay preserved; the frozen
raw publication and cleanup suites re-pass on the changed tree and
exercise the shared cleanup details.  All synthetic and offline: the
fixture's owned 127.0.0.1 loopback and cached synthetic native
fixture are the only execution; no model, tokenization transport,
pointer selection, pin, query or external service is involved.
DHA NONE.
"""

import hashlib
import json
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
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    _build,
    _ids,
    _third_original,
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
    _counts,
    dual,  # noqa: F401
)
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401, E402
from test_raw_snapshot_rows import enc  # noqa: E402

from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import ingestion_store  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_files as files  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_manifest as manifest  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_publication as publication  # noqa: E402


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


def publish(d, root, core_bytes, files, owners=None):
    return publication.publish_enriched_directory(
        d["store"],
        d["derived"],
        str(root),
        core_bytes,
        files,
        owners=_owners(d) if owners is None else owners,
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def test_staged_candidate_publishes_final_directory(dual, tmp_path, monkeypatch):  # noqa: F811
    """One genuine staged-builder candidate publishes the exact final
    core and payloads: the canonical staged core with validation state
    unproven and a null fingerprint is verified by the actual
    whole-file gate before any namespace mutation, the final core
    binds the versioned verification-policy fingerprint in passed
    state with a distinct final snapshot ID, the real fresh immutable
    directory reopen matches the verified prepublication evidence with
    the explicit core identity correspondence, the exact final
    directory is reused byte-stably, and no new annotation, tokenizer
    start or current selection occurs with the journal, original and
    derived evidence byte-unchanged."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    assert staged.validation_state == "unproven" and staged.validator_fingerprint is None
    final_core = final_core_of(staged.core_bytes)
    final_id = "sha256:" + hashlib.sha256(final_core).hexdigest()
    assert final_id != staged.candidate_id
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden)
    first = publish(d, root, staged.core_bytes, staged.files)
    assert not reached
    assert first.created and first.snapshot_id == final_id
    assert first.data.core_bytes == final_core
    assert first.data.snapshot_id == final_id
    # The verified prepublication evidence: the actual whole-file gate
    # on the staged candidate.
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
    assert expected.core_bytes == staged.core_bytes
    assert (first.data.row_map, first.data.membership, first.data.partitions) == (
        expected.row_map,
        expected.membership,
        expected.partitions,
    )
    # The explicit core identity correspondence: the exact same
    # descriptors, source and representation declarations; only the
    # validation field differs, and each core identity derives from its
    # exact bytes.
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
    assert json.loads(final_core)["validation"] == {
        "state": "passed",
        "validator_fingerprint": publication.ENRICHED_VERIFICATION_FINGERPRINT,
    }
    # The synthetic or unqualified runtime declaration stays unchanged.
    assert json.loads(final_core)["embedding"] == json.loads(staged.core_bytes)["embedding"]
    # The exact final directory on disk with the immutable modes.
    target = root / "snapshots" / final_id[7:]
    assert target.stat().st_mode & 0o777 == 0o500
    assert (target / ".core.json").read_bytes() == final_core
    assert (target / ".core.json").stat().st_mode & 0o777 == 0o400
    for path, blob in staged.files:
        assert (target / path).read_bytes() == blob
        assert (target / path).stat().st_mode & 0o777 == 0o400
    # Byte-stable reuse of the exact final directory.
    before = target.stat()
    second = publish(d, root, staged.core_bytes, staged.files)
    assert not second.created
    assert second.data == first.data
    assert stable_stat(target) == stable_stat(before)
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_descriptor_correct_mismatch_refuses_before_namespace(dual, tmp_path, monkeypatch):  # noqa: F811
    """A descriptor-correct correspondence mismatch (the descriptor
    bytes and digest recomputed over the forged lexical bytes) passes
    structural staged admission but the actual whole-file gate detects
    it where the rebuilt projection must equal the supplied file,
    refusing before any snapshot namespace change."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    by_path = dict(staged.files)
    path = next(p for p, _ in staged.files if p.endswith("terms"))
    terms = json.loads(by_path[path])
    terms["rows"][0]["terms"][0]["text"] = "forged"
    forged = enc(terms)
    core_obj = json.loads(staged.core_bytes)
    for desc in core_obj["files"]:
        if desc["path"] == path:
            desc["bytes"] = len(forged)
            desc["sha256"] = hashlib.sha256(forged).hexdigest()
    tampered_core = enc(core_obj)
    tampered_files = tuple((p, forged if p == path else blob) for p, blob in staged.files)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden)
    with pytest.raises(publication.PublicationError):
        publish(d, root, tampered_core, tampered_files)
    assert not reached
    assert list(root.iterdir()) == []


def test_non_staged_core_refuses_before_owner_or_namespace(dual, tmp_path, monkeypatch):  # noqa: F811
    """The staged-core shape and state gate is the first step of the
    validation inside the shared transaction: a structurally valid but
    already-passed stage and malformed bytes each refuse with the
    content-free PublicationError (publication_may_exist false, no
    final identity), with no owner evidence call and no snapshot
    namespace change."""
    d = dual
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    loads = []
    real = ingestion_store.load

    def counting(*args, **kwargs):
        loads.append(True)
        return real(*args, **kwargs)

    monkeypatch.setattr(ingestion_store, "load", counting)
    passed = final_core_of(staged.core_bytes)
    with pytest.raises(publication.PublicationError) as exc:
        publish(d, root, passed, staged.files)
    assert not exc.value.publication_may_exist
    assert exc.value.snapshot_id is None
    assert not loads
    assert list(root.iterdir()) == []
    with pytest.raises(publication.PublicationError) as exc:
        publish(d, root, staged.core_bytes[:-1], staged.files)
    assert not exc.value.publication_may_exist
    assert exc.value.snapshot_id is None
    assert not loads
    assert list(root.iterdir()) == []


def test_missing_current_owner_refuses_before_namespace(dual, tmp_path, monkeypatch):  # noqa: F811
    """A missing journal directory for the current owner refuses on
    the fixed existing-COMPLETE route without initializing it, before
    any snapshot namespace change, with no tokenizer start or new
    transport."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    absent = tmp_path / "absent-publication-journal"
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    owners = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent, ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2], hc[1].plan_bytes, hc[0]),
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    with pytest.raises(publication.PublicationError):
        publish(d, root, staged.core_bytes, staged.files, owners=owners)
    assert not absent.exists()
    assert not reached
    assert list(root.iterdir()) == []


def test_synthetic_failure_after_rename_keeps_truthful_may_exist(dual, tmp_path, monkeypatch):  # noqa: F811
    """An owned synthetic transaction failure after the no-replace
    rename keeps the truthful publication-may-exist outcome through
    the shared transaction: the error names the exact final identity
    and the final directory remains present with the exact final
    core."""
    d = dual
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    final_core = final_core_of(staged.core_bytes)
    final_id = "sha256:" + hashlib.sha256(final_core).hexdigest()
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    original = publication._rename_noreplace

    def rename_then_fail(parent, old, new):
        original(parent, old, new)
        raise OSError("uncertain")

    monkeypatch.setattr(publication, "_rename_noreplace", rename_then_fail)
    with pytest.raises(publication.PublicationError) as exc:
        publish(d, root, staged.core_bytes, staged.files)
    assert exc.value.publication_may_exist
    assert exc.value.snapshot_id == final_id
    assert (root / "snapshots" / final_id[7:]).is_dir()
    assert (root / "snapshots" / final_id[7:] / ".core.json").read_bytes() == final_core
