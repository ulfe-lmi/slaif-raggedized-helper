"""Integration evidence for the private original-only page store lease."""

import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_online_serving_stores import (
    FIXED,
    ORIG_SUBS,
    TEXT,
    armed_clock,
    build_existing_pair,
    fd_count,
    namespace,
    spy_existing_opens,
)


def test_original_only_reads_existing_bytes_and_releases(tmp_path, monkeypatch):
    root, revision, derived_root, _ = build_existing_pair(tmp_path)
    before = namespace(root, ORIG_SUBS)
    baseline = fd_count()
    captures = {}
    original_calls, derived_calls = spy_existing_opens(monkeypatch, captures)
    end = time.monotonic() + 15.0
    pair = stores.ExistingStorePair(end)
    try:
        assert pair.acquire_original(root) is pair
        assert type(pair.original) is OriginalStore
        assert pair.original is captures["original"]
        assert pair.original._end is end
        assert pair.derived is None
        assert fd_count() == baseline + 3
        record, blob = pair.original.read_verified(revision, max_bytes=len(TEXT))
        assert record.revision_id == revision and blob == TEXT
        with pytest.raises(stores.StorePairError, match=FIXED):
            pair.acquire(root, derived_root)
        with pytest.raises(stores.StorePairError, match=FIXED):
            pair.acquire_original(root)
    finally:
        pair.release()
    pair.release()
    assert original_calls == [(root, end)]
    assert derived_calls == []
    assert namespace(root, ORIG_SUBS) == before
    assert pair.original._closed and not pair.original._pending
    assert pair.original._owner.fds == pair.original._owner.unknown == set()
    assert fd_count() == baseline


def test_absent_original_stays_absent_and_claimed(tmp_path, monkeypatch):
    root, _, derived_root, _ = build_existing_pair(tmp_path)
    missing = tmp_path / "absent"
    baseline = fd_count()
    original_calls, derived_calls = spy_existing_opens(monkeypatch, {})
    end = time.monotonic() + 15.0
    pair = stores.ExistingStorePair(end)
    with pytest.raises(stores.StorePairError, match=FIXED):
        pair.acquire_original(str(missing))
    with pytest.raises(stores.StorePairError, match=FIXED):
        pair.acquire(root, derived_root)
    assert original_calls == [(str(missing), end)]
    assert derived_calls == []
    assert not missing.exists()
    assert pair.original is pair.derived is None
    pair.release()
    assert fd_count() == baseline


@pytest.mark.parametrize("end", [0.0, float("inf"), float("nan"), 1])
def test_invalid_end_refuses_before_open(monkeypatch, end):
    original_calls, derived_calls = spy_existing_opens(monkeypatch, {})
    pair = stores.ExistingStorePair(end)
    with pytest.raises(stores.StorePairError, match=FIXED):
        pair.acquire_original("unused")
    assert original_calls == derived_calls == []


def test_late_original_is_held_before_rollback(tmp_path, monkeypatch):
    root, _, _, _ = build_existing_pair(tmp_path)
    baseline = fd_count()
    clock = armed_clock()
    monkeypatch.setattr(stores.time, "monotonic", clock)
    end = clock() + 15.0
    pair = stores.ExistingStorePair(end)
    real_open = OriginalStore._open_existing
    acquired = []
    _, derived_calls = spy_existing_opens(monkeypatch, {})

    def late_open(cls, path, *, end):
        store = real_open(path, end=end)
        acquired.append(store)
        close = store.close

        def observe_rollback():
            assert pair.original is store
            close()

        store.close = observe_rollback
        clock.advance(15.0)
        return store

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(late_open))
    with pytest.raises(stores.StorePairError, match=FIXED):
        pair.acquire_original(root)
    assert acquired == [pair.original]
    assert pair.original._end is end
    assert pair.original._closed and not pair.original._pending
    assert pair.original._owner.fds == pair.original._owner.unknown == set()
    assert derived_calls == [] and pair.derived is None
    assert fd_count() == baseline


def test_pending_original_blocks_reserve_until_quiescent_retry(tmp_path):
    root, _, _, _ = build_existing_pair(tmp_path)
    baseline = fd_count()
    custody = stores.PageStoreCustody()
    pair = stores.ExistingStorePair(time.monotonic() + 15.0)
    custody.reserve()
    custody.attach(pair)
    pair.acquire_original(root)
    original = pair.original
    held = set(original._owner.fds)
    assert original._read_guard.acquire(blocking=False)
    try:
        with pytest.raises(stores.StorePairError, match=FIXED):
            pair.release()
        assert custody.settle() is False
        assert custody.pair is pair and pair.original is original
        with pytest.raises(stores.StorePairError, match=FIXED):
            custody.reserve()
        with pytest.raises(stores.StorePairError, match=FIXED):
            custody.retry_release()
        assert custody.pair is pair and original._owner.fds == held
        assert fd_count() == baseline + 3
    finally:
        original._read_guard.release()
        custody.retry_release()
    assert custody.pair is None
    assert original._owner.fds == original._owner.unknown == set()
    assert fd_count() == baseline
    for _ in range(2):
        custody.reserve()
        fresh = stores.ExistingStorePair(time.monotonic() + 15.0)
        custody.attach(fresh)
        fresh.acquire_original(root)
        fresh.release()
        fresh.release()
        assert custody.settle() is True
        assert custody.pair is None
    assert fd_count() == baseline


def test_original_open_interruption_keeps_identity(tmp_path, monkeypatch):
    root, _, _, _ = build_existing_pair(tmp_path)
    _, derived_calls = spy_existing_opens(monkeypatch, {})
    pair = stores.ExistingStorePair(time.monotonic() + 15.0)
    interruption = KeyboardInterrupt()

    def interrupted_open(cls, path, *, end):
        raise interruption

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(interrupted_open))
    with pytest.raises(KeyboardInterrupt) as caught:
        pair.acquire_original(root)
    assert caught.value is interruption
    assert pair.original is pair.derived is None
    assert derived_calls == []
    with pytest.raises(stores.StorePairError, match=FIXED):
        pair.acquire_original(root)


def test_original_interruption_keeps_identity_and_pending_owner(tmp_path, monkeypatch):
    root, _, _, _ = build_existing_pair(tmp_path)
    baseline = fd_count()
    custody = stores.PageStoreCustody()
    pair = stores.ExistingStorePair(time.monotonic() + 15.0)
    custody.reserve()
    custody.attach(pair)
    pair.acquire_original(root)
    interruption = KeyboardInterrupt()

    def interrupted_close():
        raise interruption

    with monkeypatch.context() as patch:
        patch.setattr(pair.original, "close", interrupted_close)
        with pytest.raises(KeyboardInterrupt) as caught:
            pair.release()
        assert caught.value is interruption
        assert custody.settle() is False
        with pytest.raises(KeyboardInterrupt) as retried:
            custody.retry_release()
        assert retried.value is interruption
        assert custody.pair is pair
    custody.retry_release()
    assert custody.pair is None
    assert pair.original._owner.fds == pair.original._owner.unknown == set()
    assert fd_count() == baseline


def test_page_reservation_and_release_are_independent_of_existing_routes(tmp_path):
    root, revision, derived_root, _ = build_existing_pair(tmp_path)
    baseline = fd_count()
    page_custody = stores.PageStoreCustody()
    page = stores.ExistingStorePair(time.monotonic() + 15.0)
    page_custody.reserve()
    page_custody.attach(page)
    page.acquire_original(root)
    try:
        for route_type in (
            stores.SearchStoreCustody,
            stores.AnswerStoreCustody,
            stores.RetainedSpanStoreCustody,
        ):
            route_custody = route_type()
            route = stores.ExistingStorePair(time.monotonic() + 15.0)

            def observe_reservations():
                with pytest.raises(stores.StorePairError, match=FIXED):
                    page_custody.reserve()
                with pytest.raises(stores.StorePairError, match=FIXED):
                    page_custody.retry_release()
                route_custody.reserve()

            with ThreadPoolExecutor(max_workers=1) as pool:
                pool.submit(observe_reservations).result(timeout=5)
            route_custody.attach(route)
            try:
                route.acquire(root, derived_root)
                with pytest.raises(stores.StorePairError, match=FIXED):
                    route.acquire_original(root)
                assert page_custody.pair is page and route_custody.pair is route
                assert page.original is not route.original
                assert page.original._owner.fds.isdisjoint(route.original._owner.fds)
                assert page.original._owner.fds.isdisjoint(route.derived._owner.fds)
                assert fd_count() == baseline + 11
            finally:
                route.release()
                route_custody.settle()
            assert route_custody.pair is None
            assert route.original._owner.fds == route.derived._owner.fds == set()
            assert page.original.read_verified(revision, max_bytes=len(TEXT))[1] == TEXT
            assert fd_count() == baseline + 3
    finally:
        page.release()
        assert page_custody.settle() is True
    assert page_custody.pair is None
    assert page.original._owner.fds == page.original._owner.unknown == set()
    assert fd_count() == baseline
