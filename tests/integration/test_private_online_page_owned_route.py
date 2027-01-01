"""Loopback HTTP evidence for operation-owned citation pages."""

import socket
from dataclasses import FrozenInstanceError
from unittest.mock import Mock

import pytest
import test_private_online_page_read as pages
import test_private_online_serving_connection as serving
from test_private_online_page_read import prepare as prepare
from test_private_online_serving_stores import spy_existing_opens

from slaif_raggedized_helper.config import ServingStoreRootsConfig
from slaif_raggedized_helper.private_online_page_inventory import prepare_page_inventory
from slaif_raggedized_helper.private_online_revision_binding import _binding_from_verified_revision
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_stores import PageStoreCustody
from slaif_raggedized_helper.source_admission import OriginalStore


def _exchange(image_id, end, **dependencies):
    fields = [(b"Host", b"synthetic-014"), (b"Authorization", b"Bearer " + pages.SUPPLIED)]
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        with socket.create_connection(listener.getsockname(), timeout=2) as peer:
            owner, _ = listener.accept()
            with owner:
                peer.sendall(serving._raw_head("GET", f"/v1/images/{image_id}", fields))
                outcome = serving._call(owner, end, **dependencies)
                assert owner.fileno() == -1
                assert outcome.kind == serving.conn.KIND_COMPLETE and outcome.reason is None
            with peer.makefile("rb") as response:
                return response.read()


def _success(png):
    return (
        b"HTTP/1.1 200 OK\r\nContent-Type: image/png\r\n"
        + f"Content-Length: {len(png)}\r\n".encode("ascii")
        + b"Cache-Control: private, no-store\r\nX-Content-Type-Options: nosniff\r\n"
        + b"Connection: close\r\n\r\n" + png
    )


def _refusal():
    body = serving._refusal_document(404, "source-unavailable", "resource unavailable")
    return serving._head_bytes(404, serving.hpr.CONTENT_JSON, len(body)) + body


@pytest.mark.parametrize("case", [
    "owned", "unauthorized", "absent-roots", "mismatched-roots", "absent-original",
    "missing-binding", "cleanup-change", "pending", "default", "borrowed",
    "owned-with-borrowed-store", "dict-without-borrowed-store",
])
def test_owned_citation_page_over_loopback(prepare, monkeypatch, tmp_path, case):
    read_verified = OriginalStore.read_verified
    reopen, record, other, events, policy_root, payload = prepare(
        principal_corpus="b" if case == "unauthorized" else "a",
    )
    borrowed = reopen.keywords["originals"]
    end = reopen.keywords["end"]
    image_id = record.binding.image_ref.image_id
    revision_id = record.revision.revision_id
    custody = PageStoreCustody()
    inventory = prepare_page_inventory(
        (record, other), max_pages=2, max_bytes=len(record.png) + len(other.png), end=end,
    )
    pair = ServingPages(inventory, custody)
    assert repr(pair) == "ServingPages(<redacted>)"
    with pytest.raises(FrozenInstanceError):
        pair.inventory = other
    original_root = str(tmp_path / "absent") if case == "absent-original" else str(borrowed.root)
    roots = ServingStoreRootsConfig(
        originals=original_root,
        derived=str(tmp_path / "derived"),
        snapshots=str(tmp_path / "snapshots"),
    )

    captures = {}
    opens, derived = spy_existing_opens(monkeypatch, captures)
    close = OriginalStore.close

    def observe_read(store, revision, *, max_bytes):
        if case == "borrowed":
            assert store is borrowed
        else:
            assert store is captures["original"] and store is not borrowed
            assert store is custody.pair.original and custody.pair.derived is None
            assert custody.pair.end is store._end is end
        events.append("verified read")
        return read_verified(store, revision, max_bytes=max_bytes)

    monkeypatch.setattr(OriginalStore, "read_verified", observe_read)
    counter, generator, rank, slot = Mock(), Mock(), Mock(), Mock()
    monkeypatch.setattr(serving.pssr, "_execute_connected_serving_search_operation", rank)
    monkeypatch.setattr(serving.sots, "admit_serving_operation", slot)
    deps = dict(
        reader=reopen.keywords["reader"], originals=None, page_records=pair,
        store_roots=roots, store_root=roots.snapshots, byte_ceiling=record.revision.source.size,
        revision_bindings={
            revision_id: _binding_from_verified_revision(record.revision, revision_id),
        },
        count_sequence=counter, generator=generator,
    )
    if case == "absent-roots":
        deps["store_roots"] = None
    elif case == "mismatched-roots":
        deps["store_root"] = str(tmp_path / "other-snapshots")
    elif case == "missing-binding":
        deps["revision_bindings"] = {}
    elif case == "default":
        del deps["page_records"]
    elif case in {"borrowed", "dict-without-borrowed-store"}:
        deps["page_records"] = {image_id: record}
    if case in {"borrowed", "owned-with-borrowed-store"}:
        deps["originals"] = borrowed

    def close_and_change_selection(store):
        close(store)
        pages._publish_selection(policy_root, 2, payload)

    def close_while_busy(store):
        assert store._read_guard.acquire(blocking=False)
        try:
            close(store)
        finally:
            store._read_guard.release()

    with monkeypatch.context() as patch:
        if case == "cleanup-change":
            patch.setattr(OriginalStore, "close", close_and_change_selection)
        elif case == "pending":
            patch.setattr(OriginalStore, "close", close_while_busy)
        response = _exchange(image_id, end, **deps)
    assert response == (_success(record.png) if case in {"owned", "borrowed"} else _refusal())
    assert events.count("verified read") == int(case in {
        "owned", "borrowed", "cleanup-change", "pending",
    })
    assert opens == (
        [(original_root, end)] if case in {"owned", "absent-original", "cleanup-change", "pending"}
        else []
    )
    if case == "pending":
        pending = custody.pair
        try:
            assert pending.original is captures["original"] and not pending.original._closed
            assert _exchange(image_id, end, **deps) == _refusal()
            assert custody.pair is pending and opens == [(original_root, end)]
        finally:
            custody.retry_release()
        assert pending.original._closed
        assert _exchange(image_id, end, **deps) == _success(record.png)
        assert opens == [(original_root, end)] * 2
    if captures.get("original") is not None:
        assert captures["original"]._closed
    assert derived == [] and custody.pair is None
    assert all(spy.mock_calls == [] for spy in (counter, generator, rank, slot))
