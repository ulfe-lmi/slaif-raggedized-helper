"""Owned citation page read evidence with local synthetic inputs."""

from dataclasses import replace
from functools import partial

import pytest
from test_private_online_page_read import prepare as prepare
from test_private_online_serving_stores import armed_clock, fd_count, spy_existing_opens
from test_private_source_read import _publish_selection

from slaif_raggedized_helper import private_online_page_read as page_read
from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper.source_admission import OriginalStore


@pytest.fixture
def owned(prepare, monkeypatch):
    verified = OriginalStore.read_verified

    def make(**kwargs):
        reopen, record, _, events, root, payload = prepare(**kwargs)
        borrowed = reopen.keywords["originals"]
        custody = stores.PageStoreCustody()
        captures = {}
        original, derived = spy_existing_opens(monkeypatch, captures)

        def read(instance, revision_id, *, max_bytes):
            assert instance is captures["original"] and instance is not borrowed
            assert custody.pair.original is instance and custody.pair.derived is None
            assert custody.pair.end is instance._end is reopen.keywords["end"]
            events.append("owned original")
            return verified(instance, revision_id, max_bytes=max_bytes)

        monkeypatch.setattr(OriginalStore, "read_verified", read)
        call = partial(reopen, originals=None, original_root=str(borrowed.root),
                       page_store_custody=custody)
        return call, record, custody, original, derived, captures, events, root, payload, borrowed

    return make


def test_owned_read_opens_only_original_and_settles_before_release(owned, monkeypatch):
    call, record, custody, opens, derived, captures, events, *_ = owned()
    baseline = fd_count()
    reader = call.keywords["reader"]
    select = reader.read_selection

    def observe(**kwargs):
        if "owned original" in events and custody.pair is None:
            assert captures["original"]._closed
            events.append("after settlement")
        return select(**kwargs)

    monkeypatch.setattr(reader, "read_selection", observe)
    assert call() is record.png
    assert opens == [(call.keywords["original_root"], call.keywords["end"])]
    assert derived == [] and custody.pair is None
    assert events.count("owned original") == events.count("after settlement") == 1
    assert fd_count() == baseline


def test_fresh_refusal_and_invalid_material_leave_no_open(owned):
    call, record, custody, opens, derived, _, _, root, payload, _ = owned()
    assert call(record=replace(record, png=record.png[:-1] + b"\x00")) is None
    _publish_selection(root, 2, payload)
    assert call(supplied_bytes=b"") is None
    assert opens == derived == [] and custody.pair is None


def test_prohibited_material_leaves_no_open(owned):
    call, _, custody, opens, derived, *_ = owned(rights="prohibited")
    assert call() is None
    assert opens == derived == [] and custody.pair is None


def test_mode_conflicts_refuse_before_policy_and_open(owned):
    call, _, custody, opens, derived, _, events, _, _, borrowed = owned()
    for change in (
        {"originals": borrowed},
        {"originals": borrowed, "original_root": None},
        {"originals": borrowed, "page_store_custody": None},
        {"original_root": None},
        {"page_store_custody": None},
        {"original_root": None, "page_store_custody": None},
        {"page_store_custody": object()},
        {"original_root": object()},
    ):
        assert call(**change) is None
    assert events == opens == derived == [] and custody.pair is None


def test_missing_original_refuses_and_settles(owned, tmp_path):
    call, _, custody, opens, derived, *_ = owned()
    missing = tmp_path / "absent"
    assert call(original_root=str(missing)) is None
    assert opens == [(str(missing), call.keywords["end"])]
    assert derived == [] and custody.pair is None and not missing.exists()


def test_pending_close_retains_owner_until_explicit_retry(owned, monkeypatch):
    call, record, custody, opens, _, captures, *_ = owned()
    baseline = fd_count()
    close = OriginalStore.close

    def busy(store):
        assert store._read_guard.acquire(blocking=False)
        try:
            close(store)
        finally:
            store._read_guard.release()

    with monkeypatch.context() as patch:
        patch.setattr(OriginalStore, "close", busy)
        assert call() is None
    pair = custody.pair
    assert pair.original is captures["original"] and fd_count() == baseline + 3
    assert call() is None and custody.pair is pair and len(opens) == 1
    custody.retry_release()
    assert custody.pair is None and pair.original._closed and fd_count() == baseline
    assert call() is record.png and fd_count() == baseline


def test_reentrant_request_during_close_preserves_reservation(owned, monkeypatch):
    call, record, custody, opens, _, _, *_ = owned()
    close = OriginalStore.close

    def competing(store):
        pair = custody.pair
        assert pair.original is store
        assert call() is None
        assert custody.pair is pair and len(opens) == 1
        with pytest.raises(stores.StorePairError):
            custody.retry_release()
        close(store)

    with monkeypatch.context() as patch:
        patch.setattr(OriginalStore, "close", competing)
        assert call() is record.png
    assert custody.pair is None


@pytest.mark.parametrize("change", ["deadline", "selection"])
def test_change_during_close_refuses_after_clean_settlement(owned, monkeypatch, change):
    call, _, custody, _, _, captures, _, root, payload, _ = owned()
    clock = armed_clock()
    monkeypatch.setattr(stores.time, "monotonic", clock)
    monkeypatch.setattr(page_read, "monotonic", clock)
    close = OriginalStore.close

    def changed(store):
        close(store)
        if change == "deadline":
            clock.advance(21.0)
        else:
            _publish_selection(root, 2, payload)

    with monkeypatch.context() as patch:
        patch.setattr(OriginalStore, "close", changed)
        assert call() is None
    assert custody.pair is None and captures["original"]._closed


def test_first_interruption_survives_close_and_settlement(owned, monkeypatch):
    call, _, custody, _, _, captures, *_ = owned()
    baseline = fd_count()
    read_fault = KeyboardInterrupt()
    close_fault = SystemExit()

    def interrupted_read(*args, **kwargs):
        raise read_fault

    def interrupted_close(store):
        assert custody.pair.original is store
        raise close_fault

    with monkeypatch.context() as patch:
        patch.setattr(OriginalStore, "read_verified", interrupted_read)
        patch.setattr(OriginalStore, "close", interrupted_close)
        with pytest.raises(KeyboardInterrupt) as caught:
            call()
        assert caught.value is read_fault
    assert custody.pair.original is captures["original"]
    custody.retry_release()
    assert custody.pair is None and fd_count() == baseline


def test_late_acquisition_leaves_pending_rollback_for_retry(owned, monkeypatch):
    call, _, custody, _, _, captures, *_ = owned()
    baseline = fd_count()
    clock = armed_clock()
    monkeypatch.setattr(stores.time, "monotonic", clock)
    monkeypatch.setattr(page_read, "monotonic", clock)
    open_existing = OriginalStore._open_existing
    rollbacks = []

    def late_open(cls, root, *, end):
        assert custody.pair.end is end and custody.pair.original is None
        store = open_existing(root, end=end)
        clock.advance(21.0)
        return store

    def pending(store):
        assert custody.pair.original is store
        rollbacks.append(store)
        raise OSError()

    with monkeypatch.context() as patch:
        patch.setattr(OriginalStore, "_open_existing", classmethod(late_open))
        patch.setattr(OriginalStore, "close", pending)
        assert call() is None
    assert rollbacks == [captures["original"]]
    assert custody.pair.original is captures["original"] and fd_count() == baseline + 3
    custody.retry_release()
    assert custody.pair is None and fd_count() == baseline
