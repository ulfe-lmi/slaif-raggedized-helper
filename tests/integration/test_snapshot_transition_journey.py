"""One-use transition over genuinely published synthetic enriched snapshots."""

from dataclasses import replace
import os
from time import monotonic

from test_enriched_snapshot_selection_composition import (
    GRANTS_OK,
    TEMPLATE_ID,
    _build,
    _counts,
    _durable,
    _ids,
    _owners,
    _third_original,
    dual,
    final_core_of,
    publish,
    readback,
    restore_owned_directories,
    selection,
    tree,
    v2,
)

__all__ = ["dual", "restore_owned_directories"]


def test_supervised_transition_readback_and_uncertainty(dual, tmp_path, monkeypatch):  # noqa: F811
    from slaif_raggedized_helper.private_snapshot_transition import EnrichedTransition

    root = tmp_path / "offline-selection"
    root.mkdir(mode=0o700)
    pointer = root / "current.json"
    _, extra = _third_original(dual, tmp_path)
    base_members = tuple(sorted({row.bundle_container_id for row in dual["wire_rows"]}))
    expanded_members = _ids(dual, extra)
    assert set(expanded_members) == {*base_members, extra} and extra not in base_members
    staged = [_build(dual, members) for members in (base_members, expanded_members)]
    candidates = [
        publish(dual, root, value.core_bytes, value.files).snapshot_id for value in staged
    ]
    baseline = _durable(dual), _counts(dual), tree(root / "snapshots")
    owners = _owners(dual)
    assert not pointer.exists()
    original_fd = dual["store"]._fd
    original_stat = os.fstat(original_fd)
    original_identity = (original_stat.st_dev, original_stat.st_ino)

    def current_policy():
        return v2.POLICY

    def attempt(index, generation, prior, *, chosen_owners=owners,
                policy_observation=current_policy, approved=lambda: True, operation=None):
        if operation is None:
            operation = EnrichedTransition(monotonic() + 25.0)
        result = operation.select(
            dual["store"], dual["derived"], str(root), candidate_snapshot_id=candidates[index],
            expected_generation=generation, expected_pointer_bytes=prior, owners=chosen_owners,
            grants=GRANTS_OK, restrictions=None, template_id=TEMPLATE_ID, policy=v2.POLICY,
            runtime=None, policy_observation=policy_observation, approved=approved,
        )
        return operation, result

    def confirm(index, generation):
        current = readback(dual, root)
        expected = selection._encode_enriched(generation, candidates[index])
        assert pointer.read_bytes() == current.pointer.pointer_bytes == expected
        assert current.pointer.generation == generation
        assert current.data.snapshot_id == candidates[index]
        assert current.data.core_bytes == final_core_of(staged[index].core_bytes)
        assert not list(root.glob(".selection-*"))
        return expected

    def unchanged(expected):
        assert pointer.read_bytes() == expected
        assert not list(root.glob(".selection-*"))
        assert (_durable(dual), _counts(dual), tree(root / "snapshots")) == baseline

    loads = []
    load = selection._Operation.load

    def observe_load(operation, originals, derived, pointer):
        loads.append(pointer.snapshot_id)
        return load(operation, originals, derived, pointer)

    monkeypatch.setattr(selection._Operation, "load", observe_load)
    first, result = attempt(0, 1, None)
    assert result is True and first.attempted is True and first.cleanup_pending is False
    assert loads == [candidates[0], candidates[0]]
    prior = confirm(0, 1)

    loads.clear()
    _, reused = attempt(1, 2, prior, operation=first)
    assert reused is False and loads == []
    unchanged(prior)

    wrong_owners = (replace(owners[0], journal_root=tmp_path / "absent-journal"), owners[1])
    refused, result = attempt(1, 2, prior, chosen_owners=wrong_owners)
    assert result is False and refused.attempted is False and refused.cleanup_pending is False
    unchanged(prior)

    real_sync = os.fsync
    for reason in ("approval", "policy"):
        staged_names = []

        def sync(fd):
            real_sync(fd)
            if not staged_names:
                staged_names.extend(root.glob(".selection-*"))

        def approval():
            return not staged_names or reason != "approval"

        def observation():
            return None if staged_names and reason == "policy" else v2.POLICY

        with monkeypatch.context() as patch:
            patch.setattr(selection.os, "fsync", sync)
            refused, result = attempt(
                1, 2, prior, approved=approval, policy_observation=observation,
            )
        assert staged_names
        assert result is False and refused.attempted is False and refused.cleanup_pending is False
        unchanged(prior)

    loads.clear()
    advanced, result = attempt(1, 2, prior)
    assert result is True and advanced.attempted is True and advanced.cleanup_pending is False
    assert loads == [candidates[1], candidates[1]]
    current = confirm(1, 2)

    # A supervisor entering later with the same prior cannot become a second writer.
    contender, result = attempt(0, 2, prior)
    assert result is False and contender.attempted is False
    unchanged(current)
    loads.clear()
    rolled_back, result = attempt(0, 3, current)
    assert result is True and rolled_back.attempted is True and rolled_back.cleanup_pending is False
    assert loads == [candidates[0], candidates[0]]
    current = confirm(0, 3)

    real_replace = os.replace
    replacements = []

    def replace_and_fault(source, destination, **kwargs):
        real_replace(source, destination, **kwargs)
        if destination == "current.json":
            replacements.append(pointer.read_bytes())
            raise OSError("synthetic post-replacement fault")

    with monkeypatch.context() as patch:
        patch.setattr(selection.os, "replace", replace_and_fault)
        uncertain, result = attempt(1, 4, current)
    assert result is False and uncertain.attempted is True
    assert replacements == [selection._encode_enriched(4, candidates[1])]
    assert uncertain.retry_cleanup() is True and uncertain.cleanup_pending is False
    unchanged(confirm(1, 4))
    assert dual["store"]._fd == original_fd
    final_stat = os.fstat(original_fd)
    assert (final_stat.st_dev, final_stat.st_ino) == original_identity
    assert not dual["derived"]._closed
