from contextlib import closing
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_page_visual_blocks as visual
from slaif_raggedized_helper.derived_store import Member, Store
from slaif_raggedized_helper.private_page_layout import PageLayout, PageTable
from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
from slaif_raggedized_helper.private_page_observation_store import publish_observation
from slaif_raggedized_helper.private_page_transcription import PageObservation
from slaif_raggedized_helper.private_page_transcription_output import PageTranscription
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.provenance_records import Block, Dependency, catalog, extraction_id
from slaif_raggedized_helper.schema import Capability, ModelIdentity, fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore
from slaif_raggedized_helper.source_evidence import _json
import test_private_page_observation_journey as journey

page = journey.page

REFUSED = "^private reviewed page blocks refused$"


@pytest.fixture
def retained(page):
    revision = page.record.revision
    scope, = catalog((revision,))
    model = ModelIdentity(
        name="synthetic", adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT, Capability.VISION, Capability.JSON_MODE}),
    )
    work = PageWork(
        page.record.binding, model, fingerprint("backend"), fingerprint("projector"),
        fingerprint("producer"),
        fingerprint({"kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json")}),
    )
    request = build_page_transcription_request(
        work.binding, model=model, request_id="synthetic",
        max_output_tokens=16, deadline_seconds=1.0,
    )
    observation = PageObservation(
        work.binding, request.request_id, PageTranscription(("Café",), False),
        work.backend_fingerprint, model, work.projector_fingerprint,
        fingerprint(request.items[0].text), None,
    )

    def publish(*, candidate=work, lines=("  Café  ", "label", "label"), unreadable=False):
        result = replace(observation, transcription=PageTranscription(lines, unreadable))
        with closing(Store(page.root)) as store:
            return publish_observation(store, candidate, result)

    return publish, work, revision


def _read(page, manifest, work, revision, authorize, *, end=None):
    return visual.read_reviewed_page_blocks(
        page.root, manifest, work, revision=revision, authorize=authorize,
        end=monotonic() + 10.0 if end is None else end,
    )


@pytest.mark.parametrize("unreadable", [False, True])
def test_reviewed_lines_become_ordered_visual_blocks(page, retained, monkeypatch, unreadable):
    publish, work, revision = retained
    lines = ("  Café  ", "label", "label") + (("[unreadable]",) if unreadable else ())
    manifest = publish(lines=lines, unreadable=unreadable)
    end = monotonic() + 10.0
    checkpoints = []
    original_read = visual.read_observation
    original_registry = visual.Registry

    def checked_read(root, locator, candidate, *, authorize, end):
        checkpoints.append("read")
        assert root == page.root and locator == manifest and candidate is work
        return original_read(root, locator, candidate, authorize=authorize, end=end)

    def checked_registry(*args):
        checkpoints.append("registry")
        return original_registry(*args)

    def authorize(candidate, cutoff):
        checkpoints.append("authority")
        assert candidate is work and cutoff == end
        with closing(OriginalStore._open_existing(page.root, end=cutoff)) as store:
            current, original = store.read_verified(revision.revision_id, max_bytes=2_000_000)
        return current == revision and original == page.original

    monkeypatch.setattr(visual, "read_observation", checked_read)
    monkeypatch.setattr(visual, "Registry", checked_registry)
    dependency, blocks = _read(page, manifest, work, revision, authorize, end=end)
    assert checkpoints == ["read", "authority", "authority", "registry", "authority"]
    assert type(dependency) is Dependency and type(blocks) is tuple
    assert dependency.extraction_id == extraction_id(dependency.definition)
    assert json.loads(dependency.definition) == {
        "kind": "reviewed-page-visual-blocks-v1", "page_work_key": page_work_key(work),
        "manifest_id": manifest, "image_id": work.binding.image_ref.image_id,
    }
    assert tuple(block.text for block in blocks) == lines
    assert len({block.block_id for block in blocks}) == len(lines)
    for index, block in enumerate(blocks):
        assert type(block) is Block
        assert block.revision_id == revision.revision_id
        assert block.extraction_id == dependency.extraction_id
        assert block.order == index and block.anchor == f"page:1:line:{index + 1}"
        assert block.text_sha256 == sha256(block.text.encode()).hexdigest()
        assert block.kind == "visual" and block.origin == "visual_transcription"
        assert block.page_ref == "page:1" and block.geometry is None and block.crop_ref is None
        expected = "reviewed visual transcription"
        if unreadable:
            expected += " with unreadable material"
        assert block.uncertainty == expected
    assert _read(page, manifest, work, revision, authorize, end=end) == (dependency, blocks)


@pytest.mark.parametrize("case", ["original", "scope", "approval", "rights", "media"])
def test_source_mismatch_fails_before_load(page, retained, monkeypatch, case):
    publish, work, revision = retained
    manifest = publish()
    if case == "original":
        work = replace(work, binding=replace(work.binding, original_sha256="0" * 64))
    elif case == "scope":
        work = replace(work, scope_fingerprint=fingerprint("another-scope"))
    else:
        changes = {
            "approval": {"processing_approved": False},
            "rights": {"redistribution_rights": "unknown"},
            "media": {"media_type": "text/plain"},
        }
        source = revision.source.model_copy(update=changes[case])
        revised_id = fingerprint({
            "version": 1, "kind": "source-revision", "source": source.model_dump(),
        })
        revision = revision.model_copy(update={"source": source, "revision_id": revised_id})
        work = replace(work, binding=replace(work.binding, source_revision=revised_id))
        if case != "approval":
            scope, = catalog((revision,))
            work = replace(work, scope_fingerprint=fingerprint({
                "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
            }))
    calls = []
    read = visual.read_observation

    def tracked_read(*args, **kwargs):
        calls.append("read")
        return read(*args, **kwargs)

    monkeypatch.setattr(visual, "read_observation", tracked_read)
    with pytest.raises(ValueError, match=REFUSED):
        _read(page, manifest, work, revision, lambda *_: True)
    assert calls == []


@pytest.mark.parametrize("deny_on", [1, 2, 3])
def test_review_absence_or_withdrawal_denies_release(page, retained, monkeypatch, deny_on):
    publish, work, revision = retained
    manifest = publish()
    checks = []
    loads = []
    load = Store.load

    def authorize(candidate, cutoff):
        checks.append((candidate, cutoff))
        return len(checks) != deny_on

    def tracked_load(store, locator):
        loads.append(locator)
        return load(store, locator)

    monkeypatch.setattr(Store, "load", tracked_load)
    with pytest.raises(ValueError, match=REFUSED) as caught:
        _read(page, manifest, work, revision, authorize)
    assert len(checks) == deny_on and caught.value.__context__ is None
    assert loads == ([] if deny_on == 1 else [manifest])


@pytest.mark.parametrize("target", ["work", "revision"])
def test_changed_caller_state_during_final_authority_is_refused(page, retained, target):
    publish, work, revision = retained
    manifest = publish()
    work, revision = deepcopy((work, revision))
    checks = []

    def authorize(candidate, cutoff):
        checks.append(cutoff)
        if len(checks) == 3:
            if target == "work":
                object.__setattr__(candidate, "producer_fingerprint", fingerprint("different"))
            else:
                object.__setattr__(revision.source, "title", "changed")
        return True

    with pytest.raises(ValueError, match=REFUSED):
        _read(page, manifest, work, revision, authorize)
    assert len(checks) == 3


def test_end_includes_projection(page, retained, monkeypatch):
    publish, work, revision = retained
    manifest = publish()
    now = monotonic()
    end = now + 10.0
    registry = visual.Registry
    checks = []

    def after_registry(*args):
        nonlocal now
        result = registry(*args)
        now = end
        return result

    def authorize(candidate, cutoff):
        checks.append(cutoff)
        return True

    monkeypatch.setattr(visual, "monotonic", lambda: now)
    monkeypatch.setattr(visual, "Registry", after_registry)
    with pytest.raises(ValueError, match=REFUSED):
        _read(page, manifest, work, revision, authorize, end=end)
    assert checks == [end, end]


def test_authority_interrupt_propagates(page, retained):
    publish, work, revision = retained

    def interrupted(*_):
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        _read(page, publish(), work, revision, interrupted)


def test_wrong_locator_and_empty_observation_are_refused(page, retained):
    publish, work, revision = retained
    empty = publish(lines=(), unreadable=True)
    with closing(Store._open_existing(page.root, end=monotonic() + 10.0)) as store:
        assert json.loads(store.load(empty).members[0].data) == {"lines": [], "unreadable": True}
    for locator in ("0" * 64, empty):
        with pytest.raises(ValueError, match=REFUSED):
            _read(page, locator, work, revision, lambda *_: True)


def test_changed_producer_pin_changes_projection_identity(page, retained):
    publish, work, revision = retained
    pinned = publish()
    changed = replace(work, producer_fingerprint=fingerprint("other-producer"))
    other = publish(candidate=changed)
    with pytest.raises(ValueError, match=REFUSED):
        _read(page, pinned, changed, revision, lambda *_: True)
    first, blocks = _read(page, pinned, work, revision, lambda *_: True)
    second, changed_blocks = _read(page, other, changed, revision, lambda *_: True)
    assert first.extraction_id != second.extraction_id
    assert {block.block_id for block in blocks}.isdisjoint(
        block.block_id for block in changed_blocks
    )


def _publish_layout(root, work, layout):
    work = replace(work, observation_format="layout-v1")
    request = build_page_transcription_request(
        work.binding, model=work.model, request_id="synthetic-layout",
        max_output_tokens=16, deadline_seconds=1.0, observation_format=work.observation_format,
    )
    observation = PageObservation(
        work.binding, request.request_id, layout, work.backend_fingerprint, work.model,
        work.projector_fingerprint, fingerprint(request.items[0].text), None,
    )
    with closing(Store(root)) as store:
        manifest = publish_observation(store, work, observation)
    return manifest, work


def test_reviewed_projection_reopens_layout_and_literals_once(page, retained, monkeypatch):
    _, literal_work, revision = retained
    layout = PageLayout(
        ("  Café  ", "label", "value", "alpha", "7", "inlet", "outlet"),
        True, (PageTable(1, (2, 3), ((4, 5),)),), ((6, 7),),
    )
    manifest, work = _publish_layout(page.root, literal_work, layout)
    loads, approvals = [], []
    load = Store.load
    end = monotonic() + 10.0

    def track_load(store, locator):
        loads.append(locator)
        return load(store, locator)

    def approved(candidate, cutoff):
        assert candidate is work and cutoff == end
        approvals.append(cutoff)
        return True

    monkeypatch.setattr(Store, "load", track_load)
    dependency, blocks, reopened = visual.read_reviewed_page_projection(
        page.root, manifest, work, revision=revision, authorize=approved, end=end,
    )
    assert loads == [manifest] and approvals == [end, end, end]
    assert type(reopened) is PageLayout and reopened == layout
    assert tuple(block.text for block in blocks) == layout.lines
    assert tuple(block.anchor for block in blocks) == tuple(
        f"page:1:line:{index}" for index in range(1, len(layout.lines) + 1)
    )
    assert all(
        block.extraction_id == dependency.extraction_id
        and block.origin == "visual_transcription"
        and block.uncertainty == "reviewed visual transcription with unreadable material"
        for block in blocks
    )
    assert _read(page, manifest, work, revision, approved, end=end) == (dependency, blocks)


def test_projection_refuses_bad_layout_format_and_withdrawn_review(page, retained):
    publish, literal_work, revision = retained
    manifest, work = _publish_layout(
        page.root, literal_work, PageLayout(("inlet", "outlet"), False, (), ((1, 2),)),
    )
    with Store(page.root) as store:
        saved = store.load(manifest)
        metadata = _json(json.loads(saved.manifest)["metadata"])
        member, = saved.members
        malformed = json.loads(member.data) | {"arrows": [[1, 3]]}
        bad_manifest = store.publish(metadata, (Member(member.name, _json(malformed)),))

    def reopen(locator, candidate, authorize):
        return visual.read_reviewed_page_projection(
            page.root, locator, candidate, revision=revision, authorize=authorize,
            end=monotonic() + 10.0,
        )

    literal_manifest = publish()
    dependency, blocks, layout = reopen(literal_manifest, literal_work, lambda *_: True)
    assert layout is None
    assert (dependency, blocks) == _read(page, literal_manifest, literal_work, revision,
                                         lambda *_: True)
    for locator, candidate in (
        (manifest, literal_work), (literal_manifest, work), (bad_manifest, work),
    ):
        with pytest.raises(ValueError, match=REFUSED):
            reopen(locator, candidate, lambda *_: True)

    reviews = iter((True, True, False))
    with pytest.raises(ValueError, match=REFUSED):
        reopen(manifest, work, lambda *_: next(reviews))
    assert next(reviews, None) is None
