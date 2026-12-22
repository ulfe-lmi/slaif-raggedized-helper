"""Expected-generation selection composition over the fixed enriched
family (PAR-011-ENRICHED-EXPECTED-SELECTION-A).

The fixed private enriched selection and read entries
(``raw_snapshot_selection.compare_and_select_enriched_data`` and
``raw_snapshot_selection.read_selected_enriched_data``) reuse the
established expected-generation transaction - the lock ownership, the
exact previous-pointer comparison under lock, the current-root
checks, the staging, the atomic replacement, the flush and the
cleanup - with the distinct enriched pointer kind and the actual
enriched directory reader given only the explicit trusted
in-process owner declarations, which require the exact admitted final
validation policy and passed identity before any selection:

- one genuine final enriched publication (the already-landed
  ``publish_enriched_directory`` from the actual staged builder
  output) on one root, with a genuine raw store independently
  configured on a second root: the enriched selection advances its
  own generation while the raw pointer bytes and the raw root stay
  stable and the raw readback is unaffected;
- a genuine advance to a different candidate with a controlled
  previous-owner observation that refuses if called: the enriched
  writer never re-verifies the previous selection with the
  candidate's owners, and the enriched read entry still verifies
  whichever pointer it returns;
- stale expected generation, an unproven candidate, a missing current
  owner and a wrong-family directory each refuse early, preserving
  the previous pointer and the durable evidence;
- the truthful uncertainty after the pointer publication has crossed
  its existing commit boundary is preserved (the owned synthetic
  transaction failures mirror the raw suite's post-rename controls);
- the versioned pointer identity: the closed canonical enriched kind
  binding the exact final snapshot identity whose core carries the
  explicitly versioned enriched verification-policy fingerprint in
  passed state, with the family-specific codec refusing the other
  kind.

All synthetic and offline: the fixture's owned 127.0.0.1 loopback and
the cached synthetic native fixture are the only execution; no model,
tokenization transport, pin, query or external service is involved.
DHA NONE.
"""

import dataclasses
import hashlib
import inspect
import json
import os
import stat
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
    digest,
    dual,  # noqa: F401
    wire,
)
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401, E402
from test_raw_snapshot_files_composition import complete  # noqa: E402
from test_raw_snapshot_rows import enc  # noqa: E402

from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402
from slaif_raggedized_helper import schema  # noqa: E402
from slaif_raggedized_helper import vector_codec  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_directory as directory,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_publication as publication,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)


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


def select(d, root, candidate, expected=None, owners=None):
    return selection.compare_and_select_enriched_data(
        d["store"],
        d["derived"],
        str(root),
        candidate,
        expected,
        owners=_owners(d) if owners is None else owners,
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def readback(d, root, owners=None):
    return selection.read_selected_enriched_data(
        d["store"],
        d["derived"],
        str(root),
        owners=_owners(d) if owners is None else owners,
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def final_core_of(staged_core_bytes):
    obj = json.loads(staged_core_bytes)
    obj["validation"] = {
        "state": "passed",
        "validator_fingerprint": publication.ENRICHED_VERIFICATION_FINGERPRINT,
    }
    return enc(obj)


def final_id_of(staged_core_bytes):
    return "sha256:" + hashlib.sha256(final_core_of(staged_core_bytes)).hexdigest()


def raw_snapshot(d):
    # The genuine raw family over the owned bundles: the raw
    # representation re-rendered with the shared synthetic native
    # runtime, one genuine batch per bundle, and the raw row map,
    # membership, dense and lexical projections built from the owned
    # stores, with the raw representation-policy identity.
    policy_hash = schema.fingerprint(
        dict(
            kind="embedding-representation-policy-v1",
            policy=dataclasses.asdict(rr.Policy()),
            batch_policy=dataclasses.asdict(rr.BatchPolicy()),
        )
    )[7:]
    rows = []
    for key in ("a", "c"):
        rev = d["journeys"][key]["rev_a"]
        metadata, members, _, result = make_bundle(d["store"], rev, d["defs"], d["runtime"])
        target = result.chunks[0]
        rep = rr.build_many(
            d["store"], metadata, members, [target.chunk_id], d["defs"][1], d["runtime"]
        )[0]
        bundle = d["bundles"][key]
        bundle_id = next(
            r.bundle_container_id for r in d["wire_rows"] if r.revision_id == rev.revision_id
        )
        scope = bundle.scope.model_dump(mode="json")
        partition = schema.fingerprint(
            dict(
                schema=1,
                corpus=scope["corpus"],
                version=scope["version"],
                labels=scope["labels"],
            )
        )
        scope_hash = schema.fingerprint(dict(kind="embedding-source-scope-v1", scope=scope))[7:]
        record = dict(
            chunk_id=rep.chunk_id,
            revision_id=rep.revision_id,
            extraction_id=rep.extraction_id,
            representation_id=rep.representation_id,
            rendered_sha256=rep.rendered_sha256,
            source_scope_sha256=scope_hash,
            input_sha256=rep.count.input_sha256,
            token_count=rep.count.count,
        )
        matrix = np.zeros((1, 1024), dtype="<f4")
        matrix[0, 0] = 1
        container = vector_codec.encode(matrix, bs.POLICY)
        batch_obj = dict(
            schema=1,
            kind="embedding-batch-v1",
            dependencies=dict(
                space_id=d["header"]["space_id"],
                inventory_id="b" * 64,
                definition_fingerprint="c" * 64,
                execution_fingerprint="e" * 64,
                tokenizer_sha256=d["defs"][1].sha256,
                representation_policy_fingerprint=policy_hash,
                normalization_policy_id=d["header"]["normalization_policy_id"],
            ),
            rows=[record],
            vector_container_sha256=container.container_sha256,
            vector_payload_sha256=container.payload_sha256,
            codec_policy_fingerprint=bs.POLICY.fingerprint(),
        )
        batch_metadata = wire(batch_obj)
        batch_id = bs.publish(d["derived"], batch_metadata, container.container)
        rows.append(
            dict(
                record,
                partition_id=partition,
                bundle_container_id=bundle_id,
                bundle_metadata_sha256=digest(bundle.metadata_json),
                batch_container_id=batch_id,
                batch_metadata_sha256=digest(batch_metadata),
                batch_row=0,
                execution_fingerprint="e" * 64,
            )
        )
    rows.sort(key=lambda r: (r["partition_id"], r["chunk_id"], r["representation_id"]))
    for index, row in enumerate(rows):
        row.update(ordinal=index, partition_row=index)
    mapping = dict(
        schema=1,
        kind="slaif-raw-row-map-v1",
        space_id=d["header"]["space_id"],
        definition_fingerprint=d["header"]["definition_fingerprint"],
        representation_policy_fingerprint=policy_hash,
        chunk_policy_fingerprint=d["header"]["chunk_policy_fingerprint"],
        normalization_policy_id=d["header"]["normalization_policy_id"],
        rows=rows,
    )
    ids = tuple(sorted({r["bundle_container_id"] for r in rows}))
    core, files = complete(d["store"], d["derived"], mapping, ids)
    return enc(core), files


def tree(root):
    items = []
    for dirpath, dirnames, filenames in os.walk(root):
        for name in sorted(dirnames + filenames):
            path = Path(dirpath) / name
            st = path.lstat()
            if path.is_file():
                items.append(
                    (
                        str(path.relative_to(root)),
                        st.st_mode,
                        hashlib.sha256(path.read_bytes()).hexdigest(),
                    )
                )
            else:
                items.append((str(path.relative_to(root)), st.st_mode, None))
    return items


def test_enriched_selection_advances_with_stable_raw_root(dual, tmp_path, monkeypatch):  # noqa: F811
    """One genuine final enriched publication on its own root: the
    enriched selection advances its own generation on the enriched
    root while the raw pointer bytes and the raw root stay stable,
    the fixed enriched readback returns the versioned pointer
    identity and the selected data, and no new annotation, tokenizer
    start or current selection occurs with the durable evidence
    unchanged."""
    d = dual

    # The genuine raw store, independently configured on its own root
    # before any enriched operation (the raw re-render uses the shared
    # synthetic native session before the tokenizer arming).
    raw_core, raw_files = raw_snapshot(d)
    reached = _forbidden_session(monkeypatch)

    # Two independently configured private roots.
    raw_root = tmp_path / "raw-root"
    raw_root.mkdir(mode=0o700)
    enriched_root = tmp_path / "enriched-root"
    enriched_root.mkdir(mode=0o700)
    raw_id = publication.publish_directory(
        d["store"], d["derived"], str(raw_root), raw_core, raw_files
    ).snapshot_id
    raw_first = selection.compare_and_select_data(
        d["store"], d["derived"], str(raw_root), raw_id, None
    )
    raw_pointer_bytes = (raw_root / "current.json").read_bytes()
    raw_tree = tree(raw_root)

    # The genuine final enriched candidate from the actual staged
    # builder output.
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    assert staged.validation_state == "unproven" and staged.validator_fingerprint is None
    final_core = final_core_of(staged.core_bytes)
    final_id = "sha256:" + hashlib.sha256(final_core).hexdigest()
    assert final_id != staged.candidate_id
    pre_trees, pre_evidence = _durable(d)
    pre_counts = _counts(d)

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden)
    published = publish(d, enriched_root, staged.core_bytes, staged.files)
    assert published.created and published.snapshot_id == final_id

    # The enriched selection advances its own generation on the
    # enriched root.
    first = select(d, enriched_root, final_id)
    assert first.pointer.generation == 1
    second = select(d, enriched_root, final_id, first.pointer.pointer_bytes)
    assert second.pointer.generation == 2

    # The versioned pointer identity on the distinct enriched kind,
    # which the raw family refuses.
    assert second.pointer.pointer_bytes == selection._encode_enriched(2, final_id)
    assert json.loads(second.pointer.pointer_bytes)["kind"] == (
        "enriched-snapshot-selection-data-v1"
    )
    assert json.loads(raw_pointer_bytes)["kind"] == "raw-snapshot-selection-data-v1"
    with pytest.raises(selection.SelectionError):
        selection.parse_pointer(second.pointer.pointer_bytes)
    with pytest.raises(selection.SelectionError):
        selection.parse_enriched_pointer(raw_pointer_bytes)
    assert (second.pointer.snapshot_id, second.pointer.core_sha256) == (final_id, final_id[7:])
    assert second.data.core_bytes == final_core
    assert second.data.snapshot_id == final_id
    assert (enriched_root / "snapshots" / final_id[7:] / ".core.json").read_bytes() == final_core

    # The fixed enriched readback.
    assert readback(d, enriched_root) == second
    assert not reached

    # The raw pointer bytes and the raw root stay stable, and the raw
    # readback is unaffected by the enriched operations.
    assert (raw_root / "current.json").read_bytes() == raw_pointer_bytes
    assert tree(raw_root) == raw_tree
    assert selection.read_selected_data(d["store"], d["derived"], str(raw_root)) == raw_first

    # No new annotation, tokenizer start or current selection.
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def test_enriched_advance_with_controlled_previous_owner_observation(dual, tmp_path, monkeypatch):  # noqa: F811
    """A genuine advance to a different candidate with a controlled
    previous-owner observation that refuses if called: the enriched
    writer compares the actual previous canonical pointer bytes under
    lock and validates only the exact candidate with its own current
    owners - a stale previous annotation policy does not block
    replacing that selection - while the enriched read entry still
    verifies whichever pointer it returns."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)

    _, bundle_e_id = _third_original(d, tmp_path)
    ids_ac = tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}))
    assert len(ids_ac) == 2
    staged_e = _build(d, _ids(d, bundle_e_id))
    staged_ac = _build(d, ids_ac)
    final_e_id = final_id_of(staged_e.core_bytes)
    final_ac_id = final_id_of(staged_ac.core_bytes)
    assert final_e_id != final_ac_id and final_e_id != staged_e.candidate_id

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    first = publish(d, root, staged_e.core_bytes, staged_e.files)
    assert first.created and first.snapshot_id == final_e_id
    first = select(d, root, final_e_id)
    assert first.pointer.generation == 1
    publish(d, root, staged_ac.core_bytes, staged_ac.files)

    # The controlled previous-owner observation: any attempt to load
    # the previous selection with the candidate's owners refuses.
    loads = []
    refused = []
    real = selection.reader.load_enriched_directory

    def observing(origins, derived_store, store_root, snapshot_id, **kwargs):
        loads.append((snapshot_id, kwargs["owners"]))
        if snapshot_id == final_e_id:
            refused.append(True)
            raise directory.DirectoryError("controlled previous-owner observation refused")
        return real(origins, derived_store, store_root, snapshot_id, **kwargs)

    monkeypatch.setattr(selection.reader, "load_enriched_directory", observing)
    second = select(d, root, final_ac_id, first.pointer.pointer_bytes)
    assert not refused
    assert second.pointer.generation == 2
    assert second.pointer.snapshot_id == final_ac_id
    # Every observed directory load was the exact candidate (the fresh
    # candidate validation and the post-replacement readback) with the
    # candidate's own current owners.
    assert [sid for sid, _ in loads] == [final_ac_id, final_ac_id]
    expected_owners = _owners(d)
    for _, owners in loads:
        assert [(o.chunk_id, o.journal_root, o.plan_bytes) for o in owners] == [
            (o.chunk_id, o.journal_root, o.plan_bytes) for o in expected_owners
        ]

    # The enriched read entry still verifies whichever pointer it
    # returns, with the caller's current owners.
    assert readback(d, root) == second
    absent = tmp_path / "absent-read-journal"
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    broken = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent, ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2], hc[1].plan_bytes, hc[0]),
    )
    with pytest.raises(selection.SelectionError):
        readback(d, root, owners=broken)
    assert not absent.exists()
    assert not reached


def test_enriched_stale_expected_generation_refused(dual, tmp_path):  # noqa: F811
    """A stale expected generation, a missing expectation with a
    current pointer and a non-pointer expectation each refuse with
    the previous pointer and the durable evidence preserved, and the
    exact comparison under lock stays enforced in the shared source."""
    d = dual
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    final_id = final_id_of(staged.core_bytes)
    publish(d, root, staged.core_bytes, staged.files)
    first = select(d, root, final_id)
    second = select(d, root, final_id, first.pointer.pointer_bytes)
    assert second.pointer.generation == 2
    for expected in (first.pointer.pointer_bytes, None, b"not a pointer"):
        with pytest.raises(selection.SelectionError) as exc:
            select(d, root, final_id, expected)
        assert not exc.value.selection_may_have_changed
    assert (root / "current.json").read_bytes() == second.pointer.pointer_bytes
    assert not list(root.glob(".selection-*"))
    assert readback(d, root) == second

    # The exact previous-pointer comparison under lock: omitting it
    # from the fixed entry's source lets a stale expectation proceed.
    source = inspect.getsource(selection.compare_and_select_enriched_data)
    needle = (
        "reader._check(\n"
        "            (None if current is None else current.pointer_bytes)"
        " == expected_pointer_bytes\n"
        "        )"
    )
    assert source.count(needle) == 1
    changed = source.replace(needle, "pass  # exact comparison omitted for control")
    scope = dict(selection.__dict__)
    exec(compile(changed, "<enriched-cas-guard-control>", "exec"), scope)
    third = scope["compare_and_select_enriched_data"](
        d["store"],
        d["derived"],
        str(root),
        final_id,
        first.pointer.pointer_bytes,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    assert third.pointer.generation == 3 and third.pointer.snapshot_id == final_id
    assert readback(d, root) == third
    print("guard_original_sha256=" + hashlib.sha256(source.encode()).hexdigest())
    print("guard_omitted_sha256=" + hashlib.sha256(changed.encode()).hexdigest())


def test_enriched_unproven_candidate_refused(dual, tmp_path):  # noqa: F811
    """A genuine staged enriched directory - the exact unproven
    candidate core and payloads in the snapshots namespace - passes
    the enriched directory reader but is refused by the exact
    admitted final validation policy and passed identity before any
    pointer mutation, leaving the verified selection readable."""
    d = dual
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    final_id = final_id_of(staged.core_bytes)
    publish(d, root, staged.core_bytes, staged.files)
    first = select(d, root, final_id)

    # The genuine staged (unproven) directory, immutable modes.
    target = root / "snapshots" / staged.candidate_id[7:]
    target.mkdir(mode=0o700)
    for path, blob in staged.files:
        p = target / path
        p.parent.mkdir(mode=0o700, exist_ok=True)
        p.write_bytes(blob)
    core_path = target / ".core.json"
    core_path.write_bytes(staged.core_bytes)
    for path, _ in staged.files:
        (target / path).chmod(0o400)
    for name in target.iterdir():
        if name.is_dir():
            name.chmod(0o500)
    core_path.chmod(0o400)
    target.chmod(0o500)

    with pytest.raises(selection.SelectionError) as exc:
        select(d, root, staged.candidate_id, first.pointer.pointer_bytes)
    assert not exc.value.selection_may_have_changed
    assert (root / "current.json").read_bytes() == first.pointer.pointer_bytes
    assert not list(root.glob(".selection-*"))
    assert readback(d, root) == first


def test_enriched_missing_current_owner_refused(dual, tmp_path, monkeypatch):  # noqa: F811
    """A current owner declaration missing a journal directory
    refuses on the fixed existing-COMPLETE route without
    initializing it, before any pointer mutation, with no tokenizer
    start or new transport."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    final_id = final_id_of(staged.core_bytes)
    publish(d, root, staged.core_bytes, staged.files)
    first = select(d, root, final_id)
    absent = tmp_path / "absent-selection-journal"
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    owners = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent, ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2], hc[1].plan_bytes, hc[0]),
    )
    with pytest.raises(selection.SelectionError) as exc:
        select(d, root, final_id, first.pointer.pointer_bytes, owners=owners)
    assert not exc.value.selection_may_have_changed
    assert not absent.exists()
    assert (root / "current.json").read_bytes() == first.pointer.pointer_bytes
    assert not list(root.glob(".selection-*"))
    assert not reached
    assert readback(d, root) == first


def test_enriched_wrong_family_directory_refused(dual, tmp_path):  # noqa: F811
    """A genuine raw snapshot directory in the enriched store root
    refuses on the enriched reader's family boundary before any
    pointer mutation, and the pointer family separation holds for
    the raw entries on the enriched root."""
    d = dual
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    final_id = final_id_of(staged.core_bytes)
    publish(d, root, staged.core_bytes, staged.files)
    first = select(d, root, final_id)

    # The genuine raw family published into the enriched store root.
    raw_core, raw_files = raw_snapshot(d)
    raw_id = publication.publish_directory(
        d["store"], d["derived"], str(root), raw_core, raw_files
    ).snapshot_id

    with pytest.raises(selection.SelectionError) as exc:
        select(d, root, raw_id, first.pointer.pointer_bytes)
    assert not exc.value.selection_may_have_changed
    assert (root / "current.json").read_bytes() == first.pointer.pointer_bytes
    assert not list(root.glob(".selection-*"))
    # The pointer family separation: the raw entries refuse the
    # enriched-kind current pointer.
    with pytest.raises(selection.SelectionError):
        selection.read_selected_data(d["store"], d["derived"], str(root))
    assert readback(d, root) == first


def test_enriched_pre_and_post_replace_failure(dual, tmp_path, monkeypatch):  # noqa: F811
    """Owned synthetic transaction failures around the no-replace
    rename keep the truthful selection-may-have-changed outcome: a
    pre-rename refusal preserves the previous pointer and a
    post-rename refusal keeps the actual selection that crossed the
    existing commit boundary."""
    d = dual
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    final_id = final_id_of(staged.core_bytes)
    publish(d, root, staged.core_bytes, staged.files)
    first = select(d, root, final_id)
    real_fsync = os.fsync
    root_stat = os.stat(root)

    # The pre-rename control refuses the staged pointer file flush;
    # the journal root flushes of the owner lifecycle pass.
    def fail_pointer_fsync(fd):
        if stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("controlled")
        return real_fsync(fd)

    with monkeypatch.context() as patch:
        patch.setattr(selection.os, "fsync", fail_pointer_fsync)
        with pytest.raises(selection.SelectionError) as exc:
            select(d, root, final_id, first.pointer.pointer_bytes)
        assert not exc.value.selection_may_have_changed
    assert readback(d, root) == first
    assert not list(root.glob(".selection-*"))

    # The post-rename control refuses only the store root flush after
    # the no-replace rename.
    def fail_root_fsync(fd):
        st = os.fstat(fd)
        if (st.st_dev, st.st_ino) == (root_stat.st_dev, root_stat.st_ino):
            raise OSError("controlled")
        return real_fsync(fd)

    with monkeypatch.context() as patch:
        patch.setattr(selection.os, "fsync", fail_root_fsync)
        with pytest.raises(selection.SelectionError) as exc:
            select(d, root, final_id, first.pointer.pointer_bytes)
        assert exc.value.selection_may_have_changed
    assert readback(d, root).pointer.generation == 2


def test_enriched_interrupt_after_replace_preserves_actual_selection(dual, tmp_path, monkeypatch):  # noqa: F811
    """An original interruption after the no-replace rename keeps the
    actual selection that crossed the existing commit boundary, with
    no staged pointer residue."""
    d = dual
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    final_id = final_id_of(staged.core_bytes)
    publish(d, root, staged.core_bytes, staged.files)
    first = select(d, root, final_id)
    replace = os.replace
    interruption = KeyboardInterrupt("after replace")

    def replace_then_interrupt(*args, **kwargs):
        replace(*args, **kwargs)
        raise interruption

    with monkeypatch.context() as patch:
        patch.setattr(selection.os, "replace", replace_then_interrupt)
        with pytest.raises(KeyboardInterrupt) as exc:
            select(d, root, final_id, first.pointer.pointer_bytes)
        assert exc.value is interruption
    current = readback(d, root)
    assert current.pointer.generation == 2
    assert not list(root.glob(".selection-*"))


def test_enriched_readback_empty_and_versioned_pointer_identity(dual, tmp_path, monkeypatch):  # noqa: F811
    """An empty configured store has no current enriched selection,
    the fixed enriched readback returns the versioned pointer
    identity with the bound final identity, and the closed codec is
    family-specific."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    assert readback(d, root) is None
    _, bundle_e_id = _third_original(d, tmp_path)
    staged = _build(d, _ids(d, bundle_e_id))
    final_core = final_core_of(staged.core_bytes)
    final_id = "sha256:" + hashlib.sha256(final_core).hexdigest()
    publish(d, root, staged.core_bytes, staged.files)
    first = select(d, root, final_id)
    assert readback(d, root) == first
    assert first.pointer.pointer_bytes == selection._encode_enriched(1, final_id)
    pointer = selection.parse_enriched_pointer(first.pointer.pointer_bytes)
    assert (pointer.generation, pointer.snapshot_id, pointer.core_sha256) == (
        1,
        final_id,
        final_id[7:],
    )
    obj = json.loads(pointer.pointer_bytes)
    assert obj["kind"] == "enriched-snapshot-selection-data-v1" and obj["schema"] == 1
    # The bound final identity carries the explicitly versioned
    # enriched verification-policy fingerprint in passed state.
    assert (first.data.snapshot_id, first.data.core_bytes) == (final_id, final_core)
    assert json.loads(final_core)["validation"] == {
        "state": "passed",
        "validator_fingerprint": publication.ENRICHED_VERIFICATION_FINGERPRINT,
    }
    # The closed codec is family-specific.
    raw_bytes = selection._encode(1, final_id)
    assert selection.parse_pointer(raw_bytes).generation == 1
    with pytest.raises(selection.SelectionError):
        selection.parse_enriched_pointer(raw_bytes)
    with pytest.raises(selection.SelectionError):
        selection.parse_pointer(first.pointer.pointer_bytes)
    for bad in (
        first.pointer.pointer_bytes + b"\n",
        first.pointer.pointer_bytes.replace(
            b'"kind":"enriched-snapshot-selection-data-v1"',
            b'"kind":"raw-snapshot-selection-data-v1"',
        ),
    ):
        with pytest.raises(selection.SelectionError):
            selection.parse_enriched_pointer(bad)
    assert not reached
