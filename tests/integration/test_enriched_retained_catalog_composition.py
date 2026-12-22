"""Retained enriched catalog composition over one held enriched pin
(PAR-011-ENRICHED-RETAINED-CATALOG-A).

The fixed private retained catalog entry
(``raw_snapshot_catalog.load_retained_enriched_catalog``) materializes
the verified enriched catalog through one active held enriched
``PinOwner`` with the exact opened stores and configured root, instead
of a directory load:

- one genuine deterministic materialization through the held pin over
  an actual final published and selected enriched snapshot: the same
  exact catalog bytes and catalog identity as the independent fixed
  directory load on that identity, the exact retained vectors, rendered
  and scope evidence, the explicitly represented original with no row,
  and the held PinData freshly revalidated before the detached result
  is released, with no new annotation, tokenizer start, selection or
  publication and byte-unchanged durable evidence;
- the actual newer selection and the current policy change both happen
  inside the same load that crosses the final boundary: the positive
  witness around the genuine materializer completes the actual newer
  selection after the real materialized parts return and before the
  final held revalidation, and the returned catalog is still the held
  generation; in the separate negative witness the test-owned current
  policy observation changes at that same point, the real
  materializer is witnessed to have completed once before the load
  refuses, and the restored policy still permits the exact retained
  output;
- a supplied catalog, data carrier, parser or callback supplies no
  authority: a crossed family (an active raw owner), a closed owner,
  wrong stores or root, a malformed deadline and a non-owner caller are
  all refused content-free before any held revalidation starts (a
  recording revalidation witness stays empty), and the next
  acquisition observes the new selection;
- the raw and the detached enriched directory entries stay compatible
  (the frozen raw and enriched catalog suites re-pass on the changed
  tree).

All synthetic and offline: the owned 127.0.0.1 loopback and the cached
synthetic native fixture are the only execution; no model,
tokenization transport, query or external service is involved.  The
retained catalog is bounded verified data only: a later pinned query
composition must still supply its own current scope and ranking
authorization.  DHA NONE.
"""

from dataclasses import FrozenInstanceError
import hashlib
import json
import sys
import time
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
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_core_of,
    final_id_of,
    publish,
    raw_snapshot,
    readback,
    select,
    tree,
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

from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_publication as publication,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)


def acquire(d, root, owner, snapshot_id, generation, observation):
    return owner._acquire_expected_enriched_selected_data(
        d["store"],
        d["derived"],
        str(root),
        snapshot_id,
        generation,
        end=time.monotonic() + 30.0,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: observation[0],
    )


def ids_ac(d):
    return tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}))


def test_retained_enriched_catalog_matches_directory_load_and_advance(dual, tmp_path, monkeypatch):  # noqa: F811
    """Materialize the verified enriched catalog through one actual
    held pin on a genuine final published and selected snapshot: the
    same exact catalog bytes and catalog identity as the independent
    fixed directory load on that identity, the actual newer selection
    completed inside the same load that crosses the final boundary
    (after the real materialized parts return and before the final
    held revalidation) while the returned catalog is still the held
    generation, the next acquisition observing the new selection, and
    the exact rows, scopes, payload evidence and original-only member
    with unchanged durable evidence."""
    d = dual

    # The genuine third original (no enriched row) and the raw
    # projections use the shared synthetic native session before the
    # tokenizer arming.
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    reached = _forbidden_session(monkeypatch)

    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)

    # Two genuine final enriched candidates from the actual staged
    # builder output; the first membership carries the original-only
    # bundle, the second is the admitted rows only.
    staged1 = _build(d, _ids(d, bundle_e_id))
    staged2 = _build(d, ids_ac(d))
    final1 = final_id_of(staged1.core_bytes)
    final2 = final_id_of(staged2.core_bytes)
    assert final1 != final2
    published1 = publish(d, root, staged1.core_bytes, staged1.files)
    assert published1.created and published1.snapshot_id == final1
    first = select(d, root, final1)
    assert first.pointer.generation == 1

    # The actual held enriched pin under its expected generation.
    observation = [v2.POLICY]
    owner = pin.PinOwner()
    held = acquire(d, root, owner, final1, 1, observation)
    assert owner.state == "ACTIVE"
    assert held.data.snapshot_id == final1
    assert held.data.core_bytes == final_core_of(staged1.core_bytes)
    assert held.data == first.data

    # The independent fixed directory load on the same identity.
    independent = catalog.load_enriched_catalog(
        d["store"],
        d["derived"],
        str(root),
        final1,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )

    # The positive witness around the genuine materializer: after the
    # real materialized parts return and before the final held
    # revalidation, the actual newer selection completes inside the
    # same load that crosses the final boundary.
    advance = {}
    real_materialize = catalog._materialize_enriched

    def positive_witness(*args, **kwargs):
        parts = real_materialize(*args, **kwargs)
        advance["published"] = publish(d, root, staged2.core_bytes, staged2.files)
        advance["second"] = select(d, root, final2, first.pointer.pointer_bytes)
        return parts

    with monkeypatch.context() as witness:
        witness.setattr(catalog, "_materialize_enriched", positive_witness)
        retained = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root)
        )

    # The actual newer selection completed during the retained
    # materialization...
    assert advance["published"].created and advance["published"].snapshot_id == final2
    second = advance["second"]
    assert second.pointer.generation == 2
    # ...and the returned catalog is still the held generation, with
    # the same exact catalog bytes and identity as the independent
    # fixed directory load on that identity.
    assert type(retained) is catalog.EnrichedCatalog
    assert all(type(row) is catalog.CatalogRow for row in retained.rows)
    assert retained == independent
    assert retained.catalog_id == independent.catalog_id
    assert retained.snapshot_id == final1
    with pytest.raises(FrozenInstanceError):
        retained.catalog_id = "x"

    # The exact final snapshot evidence: rows, scopes and payloads.
    assert len(retained.rows) == 2
    assert {json.loads(r.declaration_bytes)["ordinal"] for r in retained.rows} == {0, 1}
    wire_by_chunk = {r.chunk_id: r for r in d["wire_rows"]}
    names = {d["targets"][name].chunk_id: name for name in ("a", "c")}
    for row in retained.rows:
        wire = wire_by_chunk[json.loads(row.chunk_bytes)["chunk_id"]]
        pr = json.loads(row.declaration_bytes)["partition_row"]
        assert row.vector_bytes == d["matrix"][d["wire_rows"][pr].batch_row].tobytes()
        assert hashlib.sha256(row.rendered_bytes).hexdigest() == wire.rendered_sha256
        assert row.representation_id == wire.representation_id
        assert json.loads(row.source_bytes)["logical_id"] == names[wire.chunk_id]
    scopes = [json.loads(r.scope_bytes) for r in retained.rows]
    assert scopes[0] != scopes[1]
    for scope in scopes:
        assert (scope["corpus"], scope["version"], scope["labels"]) == ("ctx", "1", ["internal"])
    # The original-only member is retained in the membership and the
    # selected revisions, and contributes no catalog row.
    members = json.loads(retained.membership_bytes)
    assert any(e["revision_id"] == rev_e.revision_id for e in members["entries"])
    row_bundles = {json.loads(r.declaration_bytes)["bundle_container_id"] for r in retained.rows}
    assert row_bundles == {r.bundle_container_id for r in d["wire_rows"]}
    assert bundle_e_id not in row_bundles
    assert rev_e.revision_id in {json.loads(r)["revision_id"] for r in retained.revisions}

    # After the mid-load advance, the held path still emits only the
    # original admitted catalog.
    held_again = catalog.load_retained_enriched_catalog(owner, d["store"], d["derived"], str(root))
    assert held_again == retained
    assert held_again.catalog_id == retained.catalog_id
    assert held_again.snapshot_id == final1
    post_pointer = (root / "current.json").read_bytes()
    assert (root / "current.json").read_bytes() == post_pointer

    # The next acquisition observes the new selection.
    owner2 = pin.PinOwner()
    observed = acquire(d, root, owner2, final2, 2, observation)
    assert observed.pointer.generation == 2 and observed.pointer.snapshot_id == final2
    assert observed.data == second.data

    # The lifetime boundary: close releases the state machine exactly.
    owner.close()
    owner2.close()
    assert owner.state == "CLOSED" and owner2.state == "CLOSED"

    # No new annotation, tokenizer start or selection with the
    # durable evidence unchanged.
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]
    assert not reached


def test_retained_enriched_boundary_and_family_refusals(dual, tmp_path, monkeypatch):  # noqa: F811
    """A supplied catalog, data carrier, parser or callback supplies
    no authority: a crossed family (an active raw owner on its own
    genuine root), a closed owner, wrong stores or root, a malformed
    deadline and a non-owner caller are all refused content-free
    before any held revalidation starts, and the durable evidence
    stays unchanged."""
    d = dual

    # The genuine raw family and the third original use the shared
    # synthetic native session before the tokenizer arming.
    raw_core, raw_files = raw_snapshot(d)
    _, bundle_e_id = _third_original(d, tmp_path)
    reached = _forbidden_session(monkeypatch)

    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    raw_root = tmp_path / "raw-root"
    raw_root.mkdir(mode=0o700)

    staged1 = _build(d, _ids(d, bundle_e_id))
    final1 = final_id_of(staged1.core_bytes)
    publish(d, root, staged1.core_bytes, staged1.files)
    first = select(d, root, final1)
    assert first.pointer.generation == 1

    # A genuine active raw owner on its own root: the crossed family.
    raw_published = publication.publish_directory(
        d["store"], d["derived"], str(raw_root), raw_core, raw_files
    )
    selection.compare_and_select_data(
        d["store"], d["derived"], str(raw_root), raw_published.snapshot_id, None
    )
    raw_owner = pin.PinOwner()
    raw_owner.acquire_selected_data(d["store"], d["derived"], str(raw_root), deadline_ms=30000)
    assert raw_owner.state == "ACTIVE"

    # The actual active enriched pin on the enriched root.
    owner = pin.PinOwner()
    held = acquire(d, root, owner, final1, 1, [v2.POLICY])
    assert owner.state == "ACTIVE" and held.data == first.data

    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    pointer_bytes = (root / "current.json").read_bytes()
    root_tree = tree(root)

    # The recording revalidation witness: it records any held
    # revalidation that starts and delegates to the genuine check, so
    # the empty list at the end distinguishes the early boundary
    # refusals from an unexpected check whose exception would become
    # a CatalogError.
    real_check = pin.PinOwner.check
    checks = []

    def record_check(self, *args, **kwargs):
        checks.append(getattr(self.op, "kind", None))
        return real_check(self, *args, **kwargs)

    monkeypatch.setattr(pin.PinOwner, "check", record_check)

    for attempt in (
        lambda: catalog.load_retained_enriched_catalog(
            raw_owner, d["store"], d["derived"], str(raw_root)
        ),
        lambda: catalog.load_retained_enriched_catalog(
            object(), d["store"], d["derived"], str(root)
        ),
        lambda: catalog.load_retained_enriched_catalog(owner, d["derived"], d["store"], str(root)),
        lambda: catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root) + "x"
        ),
        lambda: catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root), deadline_ms=0
        ),
        lambda: catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root), deadline_ms=120001
        ),
        lambda: catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root), deadline_ms=True
        ),
    ):
        with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
            attempt()

    # The closed owner, enriched and raw.
    owner.close()
    assert owner.state == "CLOSED"
    with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
        catalog.load_retained_enriched_catalog(owner, d["store"], d["derived"], str(root))
    raw_owner.close()
    assert raw_owner.state == "CLOSED"
    with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
        catalog.load_retained_enriched_catalog(raw_owner, d["store"], d["derived"], str(raw_root))

    # Every refusal stayed before any held revalidation.
    assert checks == []
    assert (root / "current.json").read_bytes() == pointer_bytes
    assert tree(root) == root_tree
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]
    assert not reached


def test_retained_enriched_current_policy_change(dual, tmp_path, monkeypatch):  # noqa: F811
    """A current policy change at the same point where the actual
    newer selection crosses the final boundary - after the real
    materialized parts return and before the final held revalidation
    - refuses the retained catalog while the real materializer is
    witnessed to have completed once, and the pin stays active with
    the saved PinData, the original selection and the durable accepted
    state unchanged; the restored policy still permits the exact
    retained output."""
    d = dual
    _, bundle_e_id = _third_original(d, tmp_path)
    reached = _forbidden_session(monkeypatch)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)

    staged1 = _build(d, _ids(d, bundle_e_id))
    final1 = final_id_of(staged1.core_bytes)
    publish(d, root, staged1.core_bytes, staged1.files)
    first = select(d, root, final1)
    assert first.pointer.generation == 1
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    pointer_bytes = (root / "current.json").read_bytes()
    root_tree = tree(root)

    observation = [v2.POLICY]
    owner = pin.PinOwner()
    held = acquire(d, root, owner, final1, 1, observation)
    assert owner.state == "ACTIVE" and held.data == first.data

    first_catalog = catalog.load_retained_enriched_catalog(
        owner, d["store"], d["derived"], str(root)
    )
    assert first_catalog.snapshot_id == final1

    # The negative witness: the test-owned current policy observation
    # changes at the same point where the actual newer selection
    # crosses the final boundary - after the real materialized parts
    # return and before the final held revalidation.
    materialize_calls = []
    real_materialize = catalog._materialize_enriched

    def negative_witness(*args, **kwargs):
        parts = real_materialize(*args, **kwargs)
        materialize_calls.append(1)
        observation[0] = v2.POLICY_OTHER
        return parts

    with monkeypatch.context() as witness:
        witness.setattr(catalog, "_materialize_enriched", negative_witness)
        with pytest.raises(catalog.CatalogError, match="^catalog refused$"):
            catalog.load_retained_enriched_catalog(owner, d["store"], d["derived"], str(root))
    # The real materializer completed once before the load refused.
    assert materialize_calls == [1]
    # The pin stays active with the held data intact and the
    # selection and the durable accepted state unchanged.
    assert owner.state == "ACTIVE"
    assert (root / "current.json").read_bytes() == pointer_bytes
    assert tree(root) == root_tree
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]
    # The restored policy still permits the exact retained output.
    observation[0] = v2.POLICY
    assert owner.check() == held
    assert (
        catalog.load_retained_enriched_catalog(owner, d["store"], d["derived"], str(root))
        == first_catalog
    )

    owner.close()
    assert owner.state == "CLOSED"
    assert (root / "current.json").read_bytes() == pointer_bytes
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    assert not reached
    assert readback(d, root) == first
