"""Bounded owned source-only historical catalog witnesses
(objective 014, PAR-014-HISTORICAL-SOURCE-CATALOG-A).

The fixed private historical catalog entry
(``raw_snapshot_catalog.load_historical_source_catalog``)
materializes the verified enriched catalog from the actual
source-only held historical capture of
``raw_snapshot_pin.SourceOnlyPinOwner``: it borrows the exact
active capture, its original source-span admission, the exact
held snapshot and registered catalog context, and its own already
opened stores and root, keeps the existing source-only owner
guard and shared target lifetime lock through the operation, and
retains the original monotonic end.  The canonical enriched
materializer and catalog identity calculation are reused with the
existing validation and capacity budget under the owner guard
borrowed continuously across the protected work and the exact
finite original end, the relative cap starts at entry and clips
the work to the preserved original end, the active state and the
borrowed owner binding are confirmed under the actual held guard
before any revalidation or association, the held source-only
revalidation performs the current source observation and
descriptor association under that original end before protected
work and again after the exact catalog is staged, the actual
held envelope, its authorization with its own stored end, the
held value and their common finite original end are captured
under the guard before the first revalidation and kept by
identity at both observations and the final decision, with the
authorization's own stored end required to stay that captured
original end at every guarded cut - before the first
observation, before the protected materialization, before the
terminal observation and at the final decision - the captured
source-span admission's registered snapshot identity is
required to equal the exact held snapshot identity at every
guarded cut, the expected catalog identity is read from the
captured envelope, and the same effective cutoff is checked
immediately before the terminal observation and after it,
before usable return.  The focused witnesses
reuse the reviewed source-only pin setup of
``test_private_online_historical_source_pin`` directly (the
actual former selected enriched snapshot after the selection
advances, the real verified original-backed server registration
and the genuine current policy) and prove the reopened catalog
identity, immutable revision and approved row associations
match the registered values; a scope withdrawal at the usable
boundary, an elapsed end before work, an end crossed immediately
after the first genuine held revalidation, an end crossed during
result construction after the terminal observation, a detached
or different capture, an incompatible catalog context - a
different registered snapshot under the exact same absolute
end - and an authorization stored end already changed before
the call or changed just after the genuine first revalidation,
each refusing before the first observation and before any
protected materializer work, and a failed borrow (including the
busy guard) all refuse content-free, a scope change during
the staged result
construction, a terminal admission substitution carrying the
registered identity - a genuine second authorization and an
equivalent envelope with the same authorization, in neither case
observed beyond the first original observation - a relative cap
reached after the first held observation, an authorization stored
end changed during the staged result construction, a relative
cap reached during staging refusing before the terminal
observation and a close before the borrowed guard all refuse
content-free as well, each created
source-only fixture owner is closed on every exit, and the
detached catalog remains private evidence with no public route or
original-span publication.  The existing selected catalog and
source-only capture behavior is unchanged.
All synthetic and offline: the owned 127.0.0.1 loopback, the
cached synthetic native fixture and the existing retained
original test setup are the only execution; no canonical, live,
supplied-policy or service resource is touched and no production
hook is added.
Baseline NOT_RUN. DHA NONE.
"""

import json
import os
import time
from copy import copy
from dataclasses import FrozenInstanceError
from pathlib import Path
from types import SimpleNamespace
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    DOC_ID,
    SUPPLIED,
    _forbidden_session,
    _owners,
    _publish_selection,
    cited_world,  # noqa: F401
    v2,
)
from test_private_answer_citation_source import (  # noqa: E402
    _excerpt,
    _released_answer,
)
from test_private_online_historical_source_pin import (  # noqa: E402
    _admitted_setup,
    _counting_full_loads,
    _hist_start,
)
from test_private_online_source_span_admission import (  # noqa: E402
    _admitted,
    _registered,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    readback,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    evidence_citation_pack as ecp,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_address as osa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)

REQUEST_ID = "request-014-historical-source-catalog"


def test_historical_source_catalog_matches_registered_identity(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        assert owner_h.value.data == owner_a.value.data
        assert owner_h.value.end == end
        assert owner_h.op.end == end
        after_start = dict(counts)
        assert after_start == {
            "capture": 2,
            "read_selection": 6,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The independent fixed directory load on the same retained
        # identity: the registered catalog context is genuine.
        independent = catalog.load_enriched_catalog(
            da["store"],
            da["derived"],
            str(root_a),
            final_a,
            owners=_owners(da),
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
        )
        assert independent.catalog_id == admission.catalog_id
        before_full = loads["full"]
        reads_before = reads[:]
        # The historical catalog over the actual former selected
        # enriched snapshot after the selection advances.
        retained = catalog.load_historical_source_catalog(
            owner_h, da["store"], da["derived"], str(root_a))
        # The reopened catalog identity, immutable revision and
        # approved row associations match the registered values.
        assert type(retained) is catalog.EnrichedCatalog
        assert all(type(row) is catalog.CatalogRow for row in retained.rows)
        assert retained == independent
        assert retained.catalog_id == admission.catalog_id
        assert retained.snapshot_id == final_a
        assert retained.revisions == independent.revisions
        assert retained.dependencies == independent.dependencies
        assert retained.blocks == independent.blocks
        assert retained.membership_bytes == independent.membership_bytes
        assert len(retained.rows) == 1
        row = retained.rows[0]
        independent_row = independent.rows[0]
        decl = json.loads(row.declaration_bytes)
        chunk = json.loads(row.chunk_bytes)
        source = json.loads(row.source_bytes)
        assert decl["chunk_id"] == admission.chunk_id
        assert chunk["chunk_id"] == admission.chunk_id
        assert row.representation_id == admission.representation_id
        assert source["logical_id"] == DOC_ID
        assert row.chunk_bytes == independent_row.chunk_bytes
        assert row.source_bytes == independent_row.source_bytes
        assert row.scope_bytes == independent_row.scope_bytes
        assert row.rendered_bytes == independent_row.rendered_bytes
        assert row.vector_bytes == independent_row.vector_bytes
        assert row.terms == independent_row.terms
        with pytest.raises(FrozenInstanceError):
            retained.catalog_id = "x"
        # The two held revalidations under the preserved original
        # end add selected rereads only, and no protected full load
        # or verified original read runs for the materialization.
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert loads["full"] == before_full
        # The retained materialization performs exactly the one
        # bounded verified original read of the retained bundle
        # revision, and no other original I/O.
        assert reads == reads_before + [(da["revision"].revision_id, 2000000)]
        # The original end is preserved, and the factory-owned source
        # authority is not latched or consumed.
        assert owner_h.op.end == end
        assert owner_h.value.end == end
        assert admission.authorization._invalid is False
        # The detached catalog reopens identically as private evidence.
        reopened = catalog.load_historical_source_catalog(
            owner_h, da["store"], da["derived"], str(root_a))
        assert reopened == retained
        assert reopened.catalog_id == admission.catalog_id
        assert counts["read_selection"] == after_start["read_selection"] + 4
        assert loads["full"] == before_full
        assert reads == reads_before + [(da["revision"].revision_id, 2000000)] * 2
        # No public route or original-span publication: the current
        # selection is still the actual advance, unchanged.
        assert readback(db, root_a, owners=_owners(db)).pointer == advanced.pointer
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_scope_withdrawal_at_usable_boundary(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The negative witness: the current policy selection is
        # withdrawn at the same point where the actual newer
        # selection crosses the final boundary - after the real
        # materialized parts return and before the final held
        # revalidation.
        materialize_calls = []
        real_materialize = catalog._materialize_enriched

        def withdrawal_witness(*args, **kwargs):
            parts = real_materialize(*args, **kwargs)
            materialize_calls.append(1)
            _publish_selection(root, 2, payload)
            return parts

        with monkeypatch.context() as witness:
            witness.setattr(catalog, "_materialize_enriched", withdrawal_witness)
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
        # The real materializer completed once before the load
        # refused at the usable boundary.
        assert materialize_calls == [1]
        # The first revalidation passed before the withdrawal, and
        # the final revalidation's reread is the only observation
        # effect of the refusal.
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert loads["full"] == 2
        assert reads == reads_before + [(da["revision"].revision_id, 2000000)]
        # The observed withdrawal latched the factory-owned authority
        # invalid; a later recheck refuses without any further
        # reader call, and the owner stays active with the held
        # value intact.
        assert admission.authorization._invalid is True
        assert admission.authorization.recheck(deadline_ms=30000) is False
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert owner_h.state == "ACTIVE"
        assert owner_h.value.end == admission.authorization._end
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_elapsed_end_before_work(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        materialize_calls = []
        real_materialize = catalog._materialize_enriched

        def no_materialize(*args, **kwargs):
            materialize_calls.append(1)
            return real_materialize(*args, **kwargs)

        with monkeypatch.context() as point:
            point.setattr(catalog, "_materialize_enriched", no_materialize)
            # The synthetic clock crosses the preserved original end
            # before any catalog work.
            point.setattr(time, "monotonic", lambda: end + 0.005)
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
        # The elapsed original end was refused before any protected
        # work: no materialization, no full load, no observation.
        assert materialize_calls == []
        assert loads["full"] == 2
        assert reads == reads_before
        assert counts == after_start
        # The refusal is not an observed selection change: the
        # factory-owned authority is not latched and still rechecks
        # under the restored clock with one genuine selected reread
        # only, and the owner stays active.
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_h.check() == owner_h.value
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 1,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"



def test_historical_source_end_crossed_after_first_revalidation(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        materialize_calls = []
        real_materialize = catalog._materialize_enriched

        def no_materialize(*args, **kwargs):
            materialize_calls.append(1)
            return real_materialize(*args, **kwargs)

        real_revalidation = pin.SourceOnlyPinOwner._historical_held_revalidation
        revalidations = []

        def crossing_revalidation(self):
            held = real_revalidation(self)
            revalidations.append(1)
            # The bounded clock reaches the original source end
            # immediately after the first genuine held
            # revalidation.
            if len(revalidations) == 1:
                point.setattr(time, "monotonic", lambda: end + 0.005)
            return held

        with monkeypatch.context() as point:
            point.setattr(
                pin.SourceOnlyPinOwner, "_historical_held_revalidation",
                crossing_revalidation)
            point.setattr(catalog, "_materialize_enriched", no_materialize)
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
        # No protected materializer read runs after the original
        # end: the first genuine revalidation passed, and the cutoff
        # bound to the exact finite original end refused before the
        # protected work.
        assert revalidations == [1]
        assert materialize_calls == []
        assert loads["full"] == 2
        assert reads == reads_before
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 1,
        }
        # The refusal is not an observed selection change: the
        # factory-owned authority is not latched, the owner stays
        # active, and it revalidates under the restored clock with
        # one genuine selected reread only.
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_h.check() == owner_h.value
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_end_crossed_during_result_construction(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        materialize_calls = []
        real_materialize = catalog._materialize_enriched

        def staging_materialize(*args, **kwargs):
            parts = real_materialize(*args, **kwargs)
            materialize_calls.append(1)
            return parts

        real_revalidation = pin.SourceOnlyPinOwner._historical_held_revalidation
        revalidations = []

        def staging_revalidation(self):
            held = real_revalidation(self)
            revalidations.append(1)
            # The bounded clock reaches the original source end
            # during actual result construction after the terminal
            # observation.
            if len(revalidations) == 2:
                point.setattr(time, "monotonic", lambda: end + 0.005)
            return held

        with monkeypatch.context() as point:
            point.setattr(
                pin.SourceOnlyPinOwner, "_historical_held_revalidation",
                staging_revalidation)
            point.setattr(catalog, "_materialize_enriched", staging_materialize)
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
        # The staged catalog completed both genuine observations and
        # the materializer, and the cutoff bound to the exact finite
        # original end refused before the usable return.
        assert revalidations == [1, 1]
        assert materialize_calls == [1]
        assert loads["full"] == 2
        assert reads == reads_before + [(da["revision"].revision_id, 2000000)]
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        # The refusal is not an observed selection change: the
        # factory-owned authority is not latched, the owner stays
        # active, and it revalidates under the restored clock with
        # one genuine selected reread only.
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_h.check() == owner_h.value
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 3,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"

def test_historical_source_detached_and_different_capture(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The admitted immutable target is detached on disk after
        # the pin: the first held revalidation's descriptor
        # association refuses before any protected work.
        moved = str(root_a / "snapshots" / (final_a[7:] + ".moved"))
        os.rename(str(root_a / "snapshots" / final_a[7:]), moved)
        try:
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
        finally:
            os.rename(moved, str(root_a / "snapshots" / final_a[7:]))
        assert loads["full"] == 2
        assert reads == reads_before
        assert counts == after_start
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        # A different capture: the held value carries the different
        # verified retained snapshot beside the same target, and the
        # descriptor association refuses the mismatch before any
        # protected work.
        assert advanced.data.snapshot_id == final_b
        assert advanced.data != owner_h.value.data
        with monkeypatch.context() as swap:
            swap.setattr(owner_h, "value", pin.SourceOnlyPinData(
                None, advanced.data, final_b, end))
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
        assert loads["full"] == 2
        assert reads == reads_before
        assert counts == after_start
        # The owner revalidates exactly beside the unchanged first
        # owner.
        assert owner_h.check() == owner_h.value
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_incompatible_catalog_context(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    owner_b = None
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        # The real verified registration and fresh admission of the
        # different snapshot beside the held capture: its registered
        # catalog context is incompatible with the held one.
        owner_b = pin.PinOwner()
        owner_b._acquire_expected_enriched_selected_data(
            db["store"],
            db["derived"],
            str(root_a),
            final_b,
            2,
            end=time.monotonic() + 30.0,
            owners=_owners(db),
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
        )
        assert owner_b.state == "ACTIVE"
        excerpt_b = _excerpt(
            w, root_a, db, final_b, owner_b, reader, SUPPLIED,
            time.monotonic() + 20.0)
        pack_b = ecp.build_evidence_citation_pack(
            (excerpt_b,), excerpt_b.snapshot_id, excerpt_b.catalog_id,
            REQUEST_ID)
        answer_b = _released_answer(pack_b, ("E1",), REQUEST_ID)
        owner_addr_b = osa.SourceAddressOwner(1)
        binding_b = _registered(
            osa.register_answer_citations(
                owner_addr_b, answer_b, pack_b, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        admission_b = psr.admit_source_span(
            owner_addr_b, binding_b.revision_id, binding_b.span_id, reader,
            SUPPLIED, end=admission.authorization._end)
        _admitted(admission_b)
        assert admission_b.snapshot_id != admission.snapshot_id
        assert admission_b.authorization._end == admission.authorization._end
        assert admission_b.catalog_id != admission.catalog_id
        before = dict(counts)
        before["match_operations"] = list(before["match_operations"])
        before_full = loads["full"]
        reads_before = reads[:]
        # The registered catalog context is swapped for the
        # different one: the different registered snapshot under
        # the exact same absolute end.
        materialize_calls = []
        real_materialize = catalog._materialize_enriched

        def incompatible_witness(*args, **kwargs):
            parts = real_materialize(*args, **kwargs)
            materialize_calls.append(1)
            return parts

        with monkeypatch.context() as swap:
            swap.setattr(owner_h, "source_admission", admission_b)
            swap.setattr(catalog, "_materialize_enriched", incompatible_witness)
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
        # The registered snapshot identity of the different
        # fresh admission is not the exact held snapshot
        # identity: the exact bound context at the cut before
        # the first observation refuses it, and no revalidation
        # or materializer work runs.
        assert materialize_calls == []
        assert counts == before
        assert loads["full"] == before_full
        assert reads == reads_before
        # The refusal is not an observed selection change: neither
        # factory-owned authority is latched, and the original
        # registered context still revalidates the held value with
        # one genuine selected reread only.
        assert admission.authorization._invalid is False
        assert admission_b.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_h.check() == owner_h.value
        assert counts == {
            **before,
            "read_selection": before["read_selection"] + 1,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        if owner_b is not None:
            owner_b.close()
            assert owner_b.state == "CLOSED"
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_failed_borrow_boundary(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    owner_h = None
    owner_b = None
    try:
        # The recording revalidation and materializer witnesses:
        # they record any held revalidation or protected work
        # that starts and delegate to the genuine bodies, so the
        # empty lists at the end distinguish the early boundary
        # refusals from an unexpected revalidation or
        # materialization.
        real_revalidation = pin.SourceOnlyPinOwner._historical_held_revalidation
        real_materialize = catalog._materialize_enriched
        checks = []
        materialize_calls = []

        def record_revalidation(self):
            checks.append(1)
            return real_revalidation(self)

        def record_materialize(*args, **kwargs):
            materialize_calls.append(1)
            return real_materialize(*args, **kwargs)

        monkeypatch.setattr(pin.SourceOnlyPinOwner,
                             "_historical_held_revalidation", record_revalidation)
        monkeypatch.setattr(catalog, "_materialize_enriched", record_materialize)
        # A supplied data carrier or callback supplies no authority:
        # a crossed family (an active selected owner), a non-owner
        # caller, wrong stores or root, and a malformed deadline are
        # all refused content-free before any held revalidation
        # starts.
        for attempt in (
            lambda: catalog.load_historical_source_catalog(
                owner_a, da["store"], da["derived"], str(root_a)
            ),
            lambda: catalog.load_historical_source_catalog(
                object(), da["store"], da["derived"], str(root_a)
            ),
            lambda: catalog.load_historical_source_catalog(
                owner_a, da["derived"], da["store"], str(root_a)
            ),
            lambda: catalog.load_historical_source_catalog(
                owner_a, da["store"], da["derived"], str(root_a) + "x"
            ),
            lambda: catalog.load_historical_source_catalog(
                owner_a, da["store"], da["derived"], str(root_a), deadline_ms=0
            ),
            lambda: catalog.load_historical_source_catalog(
                owner_a, da["store"], da["derived"], str(root_a), deadline_ms=120001
            ),
            lambda: catalog.load_historical_source_catalog(
                owner_a, da["store"], da["derived"], str(root_a), deadline_ms=True
            ),
        ):
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                attempt()
        # The closed source-only capture refuses the borrow too.
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        owner_h.close()
        assert owner_h.state == "CLOSED"
        with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
            catalog.load_historical_source_catalog(
                owner_h, da["store"], da["derived"], str(root_a))
        # The busy owner refuses the nonblocking borrow before
        # any revalidation or materialization, and the guard is
        # free again for the exact close.
        owner_b = pin.SourceOnlyPinOwner()
        _hist_start(owner_b, da, root_a, admission)
        assert owner_b.state == "ACTIVE"
        owner_b.guard.acquire()
        try:
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_b, da["store"], da["derived"], str(root_a))
        finally:
            owner_b.guard.release()
        owner_b.close()
        assert owner_b.state == "CLOSED"
        # Every refusal stayed before any held revalidation or
        # protected work, beside the unchanged first owner.
        assert checks == []
        assert materialize_calls == []
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        if owner_h is not None:
            owner_h.close()
            assert owner_h.state == "CLOSED"
        if owner_b is not None:
            owner_b.close()
            assert owner_b.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_construction_scope_change_refuses_after_staging(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The negative witness: the real current selection changes
        # during the actual staged result construction, after the
        # real materialized parts and the computed identity.
        staged = []
        real_init = catalog.EnrichedCatalog.__init__

        def observed_init(self, *args, **kwargs):
            real_init(self, *args, **kwargs)
            _publish_selection(root, 2, payload)
            staged.append(self.catalog_id)

        monkeypatch.setattr(catalog.EnrichedCatalog, "__init__", observed_init)
        with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
            catalog.load_historical_source_catalog(
                owner_h, da["store"], da["derived"], str(root_a))
        # The exact catalog was staged with the registered
        # identity, and the terminal genuine held/current
        # observation after the construction refused before the
        # usable return.
        assert staged == [admission.catalog_id]
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert loads["full"] == 2
        assert reads == reads_before + [(da["revision"].revision_id, 2000000)]
        # The construction-time change latched the actual
        # factory-owned admission, and a later recheck refuses
        # without any further reader call.
        assert admission.authorization._invalid is True
        assert admission.authorization.recheck(deadline_ms=30000) is False
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_terminal_admission_substitution_refuses(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        # The genuine second admission of the exact same registered
        # address and absolute end, and the equivalent envelope
        # carrying the same genuine authorization.
        replacement = _admitted(psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, reader,
            SUPPLIED, end=admission.authorization._end))
        assert replacement is not admission
        assert replacement.authorization is not admission.authorization
        assert replacement.catalog_id == admission.catalog_id
        same_authorization = copy(admission)
        assert same_authorization is not admission
        assert same_authorization.authorization is admission.authorization
        after_start = dict(counts)
        reads_before = reads[:]
        # The genuine source-authority recheck observation: a
        # terminal observation under a replacement authorization
        # would show up here.
        observed = []
        auth_type = type(admission.authorization)
        genuine_recheck = auth_type.recheck

        def observed_recheck(self, *, deadline_ms):
            observed.append(self)
            return genuine_recheck(self, deadline_ms=deadline_ms)

        materialize_calls = []
        real_materialize = catalog._materialize_enriched

        def substitution_witness(substitute):
            def witness_materialize(*args, **kwargs):
                parts = real_materialize(*args, **kwargs)
                materialize_calls.append(1)
                owner_h.source_admission = substitute
                return parts

            return witness_materialize

        with monkeypatch.context() as witness:
            witness.setattr(auth_type, "recheck", observed_recheck)
            # The genuine second admission: the terminal authority
            # must not run under its authorization.
            witness.setattr(catalog, "_materialize_enriched",
                            substitution_witness(replacement))
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
            assert observed == [admission.authorization]
            # The equivalent envelope with the same authorization:
            # the captured envelope identity still refuses, with
            # no observation beyond the first original one.
            owner_h.source_admission = admission
            witness.setattr(catalog, "_materialize_enriched",
                            substitution_witness(same_authorization))
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
            assert observed == [admission.authorization] * 2
        # Each refusal stayed before the terminal observation: the
        # real materializer completed once per call, only the
        # first original observation ran per call, and no
        # factory-owned authority latched.
        assert materialize_calls == [1, 1]
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert loads["full"] == 2
        assert reads == reads_before + [(da["revision"].revision_id, 2000000)] * 2
        assert admission.authorization._invalid is False
        assert replacement.authorization._invalid is False
        # The original registered context still revalidates the
        # held value under the original authority.
        owner_h.source_admission = admission
        assert owner_h.check() == owner_h.value
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 3,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_relative_cap_from_entry_refuses(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The bounded catalog clock: real until the first genuine
        # held observation, then the observation time plus two
        # seconds, past the one second relative cap supplied to
        # the entry.
        actual_clock = time.monotonic
        real_revalidation = pin.SourceOnlyPinOwner._historical_held_revalidation
        real_load = catalog.ingestion_store.load
        observations = []
        protected_reads = []

        def observed_revalidation(self):
            capture = real_revalidation(self)
            observations.append(actual_clock() + 2.0)
            return capture

        def observed_load(*args, **kwargs):
            protected_reads.append(1)
            return real_load(*args, **kwargs)

        with monkeypatch.context() as point:
            point.setattr(
                pin.SourceOnlyPinOwner, "_historical_held_revalidation",
                observed_revalidation)
            point.setattr(catalog.ingestion_store, "load", observed_load)
            point.setattr(catalog, "time", SimpleNamespace(
                monotonic=lambda: observations[0] if observations
                else actual_clock()))
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a),
                    deadline_ms=1000)
        # The optional relative cap started at entry: the bounded
        # clock already reached it at the first genuine held
        # observation, and the cutoff refused before any protected
        # work.
        assert len(observations) == 1
        assert protected_reads == []
        assert loads["full"] == 2
        assert reads == reads_before
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 1,
        }
        # The refusal is not an observed selection change: the
        # factory-owned authority is not latched, the owner stays
        # active, and it revalidates under the restored clock with
        # one genuine selected reread only.
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_h.check() == owner_h.value
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_closed_before_borrow_refuses(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The bounded close before borrow: the owner is active at
        # the early boundary check and closed while the catalog
        # acquires the guard.
        real_enter = pin.SourceOnlyPinOwner._enter
        real_association = pin.SourceOnlyPinOwner._association
        associations = []

        def observed_enter(self):
            monkeypatch.setattr(pin.SourceOnlyPinOwner, "_enter", real_enter)
            self.close()
            return real_enter(self)

        def observed_association(self):
            associations.append(self.state)
            return real_association(self)

        with monkeypatch.context() as point:
            point.setattr(pin.SourceOnlyPinOwner, "_enter", observed_enter)
            point.setattr(
                pin.SourceOnlyPinOwner, "_association", observed_association)
            with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
        # The active state and the borrowed owner binding are
        # confirmed under the actual held guard: no revalidation or
        # descriptor association runs on the closed owner, the
        # control and the state stay unchanged, and the guard is
        # free again.
        assert owner_h.state == "CLOSED"
        assert associations == []
        assert loads["full"] == 2
        assert reads == reads_before
        assert counts == after_start
        assert owner_h.guard.acquire(blocking=False)
        owner_h.guard.release()
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_authorization_end_changed_during_construction_refuses(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The genuine authorization's own stored end drifts during
        # the actual staged result construction: the exact
        # original end binding must refuse before the terminal
        # observation.
        auth = admission.authorization
        observed = []
        real_init = catalog.EnrichedCatalog.__init__
        real_revalidation = pin.SourceOnlyPinOwner._historical_held_revalidation

        def observed_revalidation(self):
            observed.append(self.source_admission.authorization._end)
            return real_revalidation(self)

        def drifted_construction(self, *args, **kwargs):
            real_init(self, *args, **kwargs)
            object.__setattr__(auth, "_end", end + 1.0)

        with monkeypatch.context() as point:
            point.setattr(catalog.EnrichedCatalog, "__init__",
                          drifted_construction)
            point.setattr(
                pin.SourceOnlyPinOwner, "_historical_held_revalidation",
                observed_revalidation)
            with pytest.raises(catalog.CatalogError,
                               match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a))
        # The refusal is the exact original end binding before the
        # terminal observation: the materializer and the first
        # original observation completed, and the terminal genuine
        # observation never ran under the drifted stored end.
        assert observed == [end]
        assert auth._end == end + 1.0
        assert loads["full"] == 2
        assert reads == reads_before + [(da["revision"].revision_id, 2000000)]
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 1,
        }
        # The refusal is not an observed selection change: the
        # factory-owned authority is not latched, the owner stays
        # active, and it revalidates under the restored clock with
        # one genuine selected reread only.
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_h.check() == owner_h.value
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_historical_source_relative_cap_during_staging_refuses_before_terminal(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The bounded catalog clock reaches the one second relative
        # cap during the actual staged result construction: the
        # same effective deadline must refuse immediately before
        # the terminal observation.
        staged = []
        observed = []
        actual_clock = time.monotonic
        real_init = catalog.EnrichedCatalog.__init__
        real_revalidation = pin.SourceOnlyPinOwner._historical_held_revalidation

        def observed_revalidation(self):
            observed.append(True)
            return real_revalidation(self)

        def staged_construction(self, *args, **kwargs):
            real_init(self, *args, **kwargs)
            staged.append(actual_clock() + 2.0)

        with monkeypatch.context() as point:
            point.setattr(catalog.EnrichedCatalog, "__init__",
                          staged_construction)
            point.setattr(
                pin.SourceOnlyPinOwner, "_historical_held_revalidation",
                observed_revalidation)
            point.setattr(catalog, "time", SimpleNamespace(
                monotonic=lambda: staged[0] if staged else actual_clock()))
            with pytest.raises(catalog.CatalogError,
                               match="^catalog refused$"):
                catalog.load_historical_source_catalog(
                    owner_h, da["store"], da["derived"], str(root_a),
                    deadline_ms=1000)
        # The staged construction completed the materializer and
        # the first original observation only: the terminal
        # genuine observation never ran, because the same
        # effective deadline refused immediately before it.
        assert len(staged) == 1
        assert observed == [True]
        assert loads["full"] == 2
        assert reads == reads_before + [(da["revision"].revision_id, 2000000)]
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 1,
        }
        # The refusal is not an observed selection change: the
        # factory-owned authority is not latched, the owner stays
        # active, and it revalidates under the restored clock with
        # one genuine selected reread only.
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_h.check() == owner_h.value
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


@pytest.mark.parametrize("when", ("before-first", "after-first"))
def test_historical_source_authorization_end_before_protected_work_refuses(
        cited_world, tmp_path, monkeypatch, when):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The genuine authorization's own stored end drifts either
        # already before the call or just after the genuine first
        # revalidation: the exact original end binding at the
        # early cuts must refuse before any protected materializer
        # work.
        auth = admission.authorization
        original_end = end
        observed = []
        protected_reads = []
        real_revalidation = pin.SourceOnlyPinOwner._historical_held_revalidation
        real_materialize = catalog._materialize_enriched

        def observed_revalidation(self):
            observed.append(self.source_admission.authorization._end)
            held = real_revalidation(self)
            if when == "after-first" and len(observed) == 1:
                object.__setattr__(auth, "_end", original_end + 1.0)
            return held

        def observed_materialize(*args):
            protected_reads.append(True)
            return real_materialize(*args)

        try:
            if when == "before-first":
                object.__setattr__(auth, "_end", original_end + 1.0)
            with monkeypatch.context() as point:
                point.setattr(catalog, "_materialize_enriched",
                              observed_materialize)
                point.setattr(
                    pin.SourceOnlyPinOwner, "_historical_held_revalidation",
                    observed_revalidation)
                with pytest.raises(catalog.CatalogError,
                                   match="^catalog refused$"):
                    catalog.load_historical_source_catalog(
                        owner_h, da["store"], da["derived"], str(root_a))
            # The exact original end binding at the early cuts:
            # zero protected materializer work at either cut, and
            # the first genuine observation runs only in the
            # after-first case, under the unchanged stored end.
            assert protected_reads == []
            if when == "before-first":
                assert observed == []
                assert counts == after_start
            else:
                assert observed == [original_end]
                assert counts == {
                    **after_start,
                    "read_selection": after_start["read_selection"] + 1,
                }
            assert auth._end == original_end + 1.0
            assert loads["full"] == 2
            assert reads == reads_before
            # The refusal is not an observed selection change: the
            # factory-owned authority is not latched and the owner
            # stays active.  The original stored end is restored
            # before the ordinary positive revalidation, which
            # then adds one genuine selected reread only.
            assert admission.authorization._invalid is False
            assert owner_h.state == "ACTIVE"
            object.__setattr__(auth, "_end", original_end)
            assert owner_h.check() == owner_h.value
            if when == "before-first":
                assert counts == {
                    **after_start,
                    "read_selection": after_start["read_selection"] + 1,
                }
            else:
                assert counts == {
                    **after_start,
                    "read_selection": after_start["read_selection"] + 2,
                }
            assert owner_a.state == "ACTIVE"
        finally:
            object.__setattr__(auth, "_end", original_end)
    finally:
        assert not reached
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"
