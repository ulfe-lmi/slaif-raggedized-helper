"""One synthetic observation retained for independent supervised readers."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from threading import Barrier
from time import monotonic

import pytest

from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_page_transcription import PageObservation
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_page_observation_journey import (
    _RESERVE,
    _exercise,
    page,  # noqa: F401 - shared pytest fixture
)


def _scope_fingerprint(scope):
    return fingerprint({
        "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
    })


def _outside_derived(root):
    return {
        path.relative_to(root): path.read_bytes() if path.is_file() else None
        for path in root.rglob("*")
        if path.relative_to(root).parts[0] != "derived"
    }


def test_one_observation_serves_overlapping_supervised_reads(page, monkeypatch):  # noqa: F811
    from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
    from slaif_raggedized_helper.private_page_observation_store import (
        publish_observation,
        read_observation,
    )

    root = Path(page.root)
    source = page.record.revision.source
    with closing(OriginalStore(root)) as originals:
        later = originals.admit(
            root.parent / "approved", source.model_copy(update={"version": "2"}),
        )
    assert later.revision_id != page.record.revision.revision_id
    assert later.blob == page.record.revision.blob
    original_scope, = catalog((page.record.revision,))
    later_scope, = catalog((later,))
    originals_before = _outside_derived(root)

    witness = _exercise(page, monkeypatch, case="success")
    observation = witness.run()
    work = PageWork(
        binding=page.record.binding,
        model=witness.model,
        backend_fingerprint=witness.backend,
        projector_fingerprint=observation.projector_fingerprint,
        producer_fingerprint=fingerprint({
            "build": "synthetic-build", "checkpoint": "synthetic-checkpoint",
            "quantization": "synthetic-quantization", "template": "synthetic-response-template",
            "preprocessing": "synthetic-png", "output_limit": _RESERVE,
            "decoding": "synthetic-policy",
        }),
        scope_fingerprint=_scope_fingerprint(original_scope),
    )
    key = page_work_key(work)
    with closing(Store(root)) as store:
        manifest = publish_observation(store, work, observation)
        snapshot = store.load(manifest)
    assert tuple(member.name for member in snapshot.members) == ("transcription",)
    locators = {key: manifest}

    def reopen(candidate, authorize, end):
        locator = locators.get(page_work_key(candidate))
        if locator is None:
            return None
        return read_observation(str(root), locator, candidate, authorize=authorize, end=end)

    load = Store.load
    both_loading = Barrier(2)

    def overlapping_load(store, locator):
        assert locator == manifest
        both_loading.wait(timeout=5.0)
        return load(store, locator)

    def current(candidate, cutoff):
        with closing(OriginalStore._open_existing(str(root), end=cutoff)) as store:
            revision, content = store.read_verified(
                candidate.binding.source_revision, max_bytes=2_000_000,
            )
        assert revision.blob == candidate.binding.original_sha256 and content == page.original
        scope, = catalog((revision,))
        return (
            scope.processing_approved
            and scope.redistribution_rights == "allowed"
            and scope.labels == ("staff",)
            and candidate.scope_fingerprint == _scope_fingerprint(scope)
        )

    def read_one():
        end = monotonic() + 10.0
        checks = []

        def authorize(candidate, cutoff):
            assert candidate == work and cutoff == end
            checks.append(candidate)
            return current(candidate, cutoff)

        retained = reopen(work, authorize, end)
        assert checks == [work, work]
        return retained

    with monkeypatch.context() as patch:
        patch.setattr(Store, "load", overlapping_load)
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(read_one)
            second = pool.submit(read_one)
            for future in (first, second):
                retained = future.result(timeout=12.0)
                assert type(retained) is PageObservation and retained == observation

    later_binding = replace(work.binding, source_revision=later.revision_id)
    changed_revision = replace(
        work, binding=later_binding, scope_fingerprint=_scope_fingerprint(later_scope),
    )
    stale_scope = original_scope.model_copy(update={"redistribution_rights": "unknown"})
    changed_scope = replace(work, scope_fingerprint=_scope_fingerprint(stale_scope))
    assert changed_scope.binding == work.binding
    assert current(changed_revision, monotonic() + 10.0) is True
    assert current(changed_scope, monotonic() + 10.0) is False
    assert changed_revision.binding.png_sha256 == changed_scope.binding.png_sha256
    assert len({key, page_work_key(changed_revision), page_work_key(changed_scope)}) == 3
    for changed in (changed_revision, changed_scope):
        assert reopen(changed, current, monotonic() + 10.0) is None
        with pytest.raises(ValueError):
            read_observation(
                str(root), manifest, changed, authorize=current, end=monotonic() + 10.0,
            )

    allowed = True
    release_checks = []

    def withdraw_during_load(store, locator):
        nonlocal allowed
        loaded = load(store, locator)
        allowed = False
        return loaded

    def revocable(candidate, cutoff):
        release_checks.append(allowed)
        return allowed and current(candidate, cutoff)

    with monkeypatch.context() as patch:
        patch.setattr(Store, "load", withdraw_during_load)
        with pytest.raises(ValueError):
            reopen(work, revocable, monotonic() + 10.0)
    assert release_checks == [True, False]

    locators.pop(key)
    assert reopen(work, current, monotonic() + 10.0) is None
    locators[key] = "0" * 64
    with pytest.raises(ValueError):
        reopen(work, current, monotonic() + 10.0)

    assert len(witness.posts) == len(witness.observations) == 1
    assert _outside_derived(root) == originals_before
