"""Controlled paired-source witness for enrichment variant admission
(OAP PAR-011-PAIRED-SOURCE-WITNESS-A).

One actual fixture is reused end to end through the existing
publication composition fixture (which assembles the canonical core
and files): the owned native-backed source lineage is published as
two genuinely source-validated raw snapshots into two independent
private variant roots.  Both variants are raw snapshots serving as
explicit stand-ins; they differ only in the non-comparability
validation fingerprint, so the witness establishes the actual
pin/source mechanics only.

The authoritative source-lineage assertions (the declaration
revision, extraction and chunk IDs bound directly to their decoded
owned chunk, revision and extraction entries, and the verified
revision entry referencing the original) are kept separate from the
raw-stand-in-only equalities (scope, rendered text, vectors, terms
and representation IDs), which a future enriched variant would
legitimately differ on.  The witness asserts no atomic pair selection
and no current-runtime relevance result: the pins are independently
retained pinned artifacts.  The cheapest extension for a genuine
source-mismatch case is a second fixture over different source text,
reusing this same publish/select/pin/catalog flow so the lineage
identities actually diverge; a future enriched variant is the same
flow with an enrichment pass producing a different core over the
unchanged lineage.

Offline synthetic and owned only: the authorized native fixture
packages are read, never written; every store and root is private
scratch.  No representative measurement, comparison admission,
publication eligibility, renderer ownership or measured quality is
conferred.
"""
import hashlib
import json
import time

import pytest

from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401
from test_raw_snapshot_publication_composition import fixture
from test_raw_snapshot_source_rows_composition import actual  # noqa: F401,F811
from slaif_raggedized_helper import raw_snapshot_catalog as catalog
from slaif_raggedized_helper import raw_snapshot_pin as pin
from slaif_raggedized_helper import raw_snapshot_publication as publication
from slaif_raggedized_helper import raw_snapshot_selection as selection


def variant_core(base_core, fingerprint):
    # The existing canonical validator fingerprint approach: one
    # non-comparability metadata leaf changes, so the content-addressed
    # snapshot ID and the catalog identity legitimately differ per
    # variant while every source-derived byte stays the same.
    altered = json.loads(base_core)
    altered["validation"]["validator_fingerprint"] = fingerprint
    return json.dumps(altered, sort_keys=True, separators=(",", ":")).encode()


def paired(actual, tmp_path):  # noqa: F811
    originals, derived, base_core, files, _ = fixture(actual, tmp_path)
    root_a = tmp_path / "variant-a"
    root_b = tmp_path / "variant-b"
    root_a.mkdir(mode=0o700)
    root_b.mkdir(mode=0o700)
    core_a = variant_core(base_core, "a" * 64)
    core_b = variant_core(base_core, "b" * 64)
    assert core_a != core_b
    snap_a = publication.publish_directory(originals, derived, str(root_a), core_a, files)
    snap_b = publication.publish_directory(originals, derived, str(root_b), core_b, files)
    sel_a = selection.compare_and_select_data(
        originals, derived, str(root_a), snap_a.snapshot_id, None)
    sel_b = selection.compare_and_select_data(
        originals, derived, str(root_b), snap_b.snapshot_id, None)
    return (originals, derived, str(root_a), str(root_b), base_core, core_a, core_b,
            files, snap_a, snap_b, sel_a, sel_b)


def test_paired_variants_bind_shared_source_lineage(actual, tmp_path):  # noqa: F811
    (originals, derived, root_a, root_b, base_core, core_a, core_b, files,
     snap_a, snap_b, sel_a, sel_b) = paired(actual, tmp_path)
    # Each variant keeps its own verified source-derived snapshot ID:
    # the published ID is the content address of the variant core and
    # the published directory stores exactly those core bytes.
    assert snap_a.created and snap_b.created
    assert snap_a.snapshot_id == "sha256:" + hashlib.sha256(core_a).hexdigest()
    assert snap_b.snapshot_id == "sha256:" + hashlib.sha256(core_b).hexdigest()
    assert snap_a.snapshot_id != snap_b.snapshot_id
    assert snap_a.data.core_bytes == core_a and snap_b.data.core_bytes == core_b
    # The only legitimate per-variant difference is the
    # non-comparability validation fingerprint.
    obj_a, obj_b = json.loads(core_a), json.loads(core_b)
    assert obj_a["validation"]["validator_fingerprint"] == "a" * 64
    assert obj_b["validation"]["validator_fingerprint"] == "b" * 64
    assert {k for k in obj_a if obj_a[k] != obj_b[k]} == {"validation"}
    # Retrieved owned row/manifest/catalog evidence: one real catalog
    # per variant root, each binding the same owned revision,
    # dependency and block bytes.
    cat_a = catalog.load_catalog(originals, derived, root_a, snap_a.snapshot_id)
    cat_b = catalog.load_catalog(originals, derived, root_b, snap_b.snapshot_id)
    assert cat_a.snapshot_id != cat_b.snapshot_id
    assert cat_a.catalog_id != cat_b.catalog_id
    assert cat_a.core_bytes != cat_b.core_bytes
    assert cat_a.row_map_bytes == cat_b.row_map_bytes
    assert cat_a.revisions == cat_b.revisions
    assert cat_a.dependencies == cat_b.dependencies
    assert cat_a.blocks == cat_b.blocks
    assert len(cat_a.rows) == len(cat_b.rows) == 3
    decoded_revisions = [json.loads(b) for b in cat_a.revisions]
    decoded_dependencies = [json.loads(b) for b in cat_a.dependencies]
    for row_a, row_b in zip(cat_a.rows, cat_b.rows):
        decl_a = json.loads(row_a.declaration_bytes)
        decl_b = json.loads(row_b.declaration_bytes)
        assert decl_a == decl_b
        # Authoritative source lineage: the declaration revision,
        # extraction and chunk IDs bind directly to their decoded
        # owned entries, and the verified revision entry references
        # the original this row carries.
        source_a = json.loads(row_a.source_bytes)
        source_b = json.loads(row_b.source_bytes)
        assert source_a == source_b
        revision = next(r for r in decoded_revisions
                        if r["revision_id"] == decl_a["revision_id"])
        assert revision["source"] == source_a
        extraction = next(d for d in decoded_dependencies
                          if d["extraction_id"] == decl_a["extraction_id"])
        assert extraction["revision_id"] == decl_a["revision_id"]
        chunk = json.loads(row_a.chunk_bytes)
        assert (chunk["chunk_id"], chunk["revision_id"], chunk["extraction_id"]) == \
            (decl_a["chunk_id"], decl_a["revision_id"], decl_a["extraction_id"])
        # Raw-stand-in-only equalities: both variants are raw
        # snapshots serving as explicit stand-ins over the same
        # fixture, so these values are equal by construction; a
        # future enriched variant would legitimately differ here
        # while the lineage above remains the invariant.
        assert json.loads(row_a.chunk_bytes) == json.loads(row_b.chunk_bytes)
        assert row_a.scope_bytes == row_b.scope_bytes
        assert row_a.rendered_bytes == row_b.rendered_bytes
        assert row_a.representation_id == row_b.representation_id
        assert row_a.vector_bytes == row_b.vector_bytes
        assert row_a.terms == row_b.terms
    # Whole-snapshot equality is explicitly not the invariant: the
    # catalogs and snapshot data differ exactly where the variant
    # cores differ.
    assert cat_a != cat_b
    print("phases=lineage_binding:1,standin_split:1,catalog_pair:1")


def test_independent_pins_survive_actual_pointer_move(actual, tmp_path):  # noqa: F811
    (originals, derived, root_a, root_b, base_core, core_a, core_b, files,
     snap_a, snap_b, sel_a, sel_b) = paired(actual, tmp_path)
    # Each variant root selected its own snapshot at its own generation.
    assert sel_a.pointer.snapshot_id == snap_a.snapshot_id
    assert sel_a.pointer.generation == 1
    assert sel_b.pointer.snapshot_id == snap_b.snapshot_id
    assert sel_b.pointer.generation == 1
    # Failure-safe cleanup begins before the first acquisition: a
    # failed second acquisition still releases the first pin.
    owner_a = pin.PinOwner()
    with owner_a:
        held_a = owner_a.acquire_selected_data(originals, derived, root_a)
        owner_b = pin.PinOwner()
        with owner_b:
            held_b = owner_b.acquire_selected_data(originals, derived, root_b)
            assert held_a.data.snapshot_id == snap_a.snapshot_id
            assert held_b.data.snapshot_id == snap_b.snapshot_id
            # A real selected-pointer move in one root: publish a
            # distinct third raw snapshot into root A and take the
            # actual compare-and-select over the exact previous
            # pointer bytes.
            core_c = variant_core(base_core, "c" * 64)
            snap_c = publication.publish_directory(
                originals, derived, root_a, core_c, files)
            assert snap_c.snapshot_id != snap_a.snapshot_id
            moved = selection.compare_and_select_data(
                originals, derived, root_a, snap_c.snapshot_id,
                sel_a.pointer.pointer_bytes)
            assert moved.pointer.snapshot_id == snap_c.snapshot_id
            assert moved.pointer.generation == 2
            # Both held pins remain usable after the move: the
            # independently retained pinned artifact in root B is
            # unaffected by the other root, and the pin in the moved
            # root revalidates its own retained snapshot.
            assert owner_a.check() == held_a
            assert owner_b.check() == held_b
    assert owner_a.state == "CLOSED" and owner_b.state == "CLOSED"
    # No atomic pair selection is asserted: the root-A move left the
    # root-B selected pointer byte-identical, and no current-runtime
    # relevance result is claimed by this witness.
    assert selection.read_selected_data(originals, derived, root_b).pointer == sel_b.pointer
    print("phases=pin_pair:1,pointer_move:1,retained_pins:1,no_pair_selection:1")


def test_stale_expected_generation_refuses_on_expected_route(actual, tmp_path):  # noqa: F811
    (originals, derived, root_a, root_b, base_core, core_a, core_b, files,
     snap_a, snap_b, sel_a, sel_b) = paired(actual, tmp_path)
    end = time.monotonic() + 60.0
    # The existing expected acquisition route accepts the exact
    # current selected ID and generation.
    owner = pin.PinOwner()
    with owner:
        value = owner._acquire_expected_selected_data(
            originals, derived, root_a, sel_a.pointer.snapshot_id,
            sel_a.pointer.generation, end=end)
        assert value.pointer == sel_a.pointer
        assert value.data.snapshot_id == snap_a.snapshot_id
        assert owner.state == "ACTIVE"
    # A real same-ID reselection advances the selected generation.
    resel = selection.compare_and_select_data(
        originals, derived, root_a, snap_a.snapshot_id, sel_a.pointer.pointer_bytes)
    assert resel.pointer.snapshot_id == snap_a.snapshot_id
    assert resel.pointer.generation == sel_a.pointer.generation + 1
    # The actual stale expected-generation expectation now refuses on
    # the same route with the exact content-free pin refusal.
    stale = pin.PinOwner()
    with stale:
        with pytest.raises(pin.PinError) as caught:
            stale._acquire_expected_selected_data(
                originals, derived, root_a, snap_a.snapshot_id,
                sel_a.pointer.generation, end=end)
    assert caught.value.args == ("snapshot lifetime refused",)
    # Observed after the refused acquisition: no usable pin.
    assert stale.state == "CLOSED" and stale.value is None and stale.target is None
    print("phases=expected_accept:1,reselect:1,stale_refusal:1")
