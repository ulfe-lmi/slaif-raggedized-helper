"""Private inventory evidence from admitted synthetic PDF page records."""

import time
from dataclasses import FrozenInstanceError, replace

import pytest
import test_private_online_page_read

from slaif_raggedized_helper import private_online_page_inventory as inventory

_FAILURE = "^private page inventory unavailable$"
prepare = test_private_online_page_read.prepare


def _prepare(records, **overrides):
    options = dict(max_pages=4, max_bytes=1024, end=time.monotonic() + 10.0)
    return inventory.prepare_page_inventory(records, **(options | overrides))


def test_exact_caps_keep_distinct_authorized_page_ids(prepare):
    _, record, other, *_ = prepare()
    assert record.png is other.png
    first_id = record.binding.image_ref.image_id
    second_id = other.binding.image_ref.image_id
    assert first_id != second_id
    pages = _prepare((record, other), max_pages=2, max_bytes=2 * len(record.png))
    for image_id, original in ((first_id, record), (second_id, other)):
        page = pages.lookup(image_id)
        assert page.revision == original.revision
        assert page.revision is not original.revision
        assert page.document_id == original.document_id
        assert page.scope_bytes == original.scope_bytes
        assert page.png is original.png
    assert pages.lookup(first_id.upper()) is None
    assert pages.lookup("0" * 64) is None
    assert pages.lookup(first_id.encode()) is None
    assert first_id not in repr(pages)
    assert record.document_id not in repr(pages.lookup(first_id))
    with pytest.raises(FrozenInstanceError):
        pages._pages = {}
    with pytest.raises(TypeError):
        pages._pages[first_id] = other


def test_empty_roster(prepare):
    _, record, *_ = prepare()
    assert _prepare((), max_pages=1, max_bytes=1).lookup(
        record.binding.image_ref.image_id
    ) is None


def test_duplicate_ids_refuse(prepare):
    _, record, *_ = prepare()
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare((record, record))


def test_scope_and_descriptor_mismatches_refuse(prepare):
    _, record, other, *_ = prepare()
    wrong_blob = record.revision.model_copy(update={"blob": "0" * 64})
    wrong_descriptor = record.revision.model_copy(update={"revision_id": "sha256:" + "0" * 64})
    for mismatch in (
        replace(record, document_id=other.document_id),
        replace(record, scope_bytes=other.scope_bytes),
        replace(record, scope_bytes=record.scope_bytes + b"\n"),
        replace(record, binding=other.binding),
        replace(record, binding=replace(record.binding, original_sha256="0" * 64)),
        replace(record, revision=wrong_blob),
        replace(record, revision=wrong_descriptor),
    ):
        with pytest.raises(ValueError, match=_FAILURE):
            _prepare((mismatch,))


@pytest.mark.parametrize("rights", ("prohibited", "unknown"))
def test_explicit_redistribution_required(prepare, rights):
    _, record, *_ = prepare(rights=rights)
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare((record,))


def test_png_material_mismatches_refuse(prepare):
    _, record, *_ = prepare()
    for mismatch in (
        replace(record, png=b"\x00" + record.png[1:]),
        replace(record, png=record.png[:-1] + b"\x00"),
        replace(record, binding=replace(record.binding, width=2)),
        replace(record, png=bytearray(record.png)),
        replace(record, png=record.png[:32]),
    ):
        with pytest.raises(ValueError, match=_FAILURE):
            _prepare((mismatch,))


def test_limits_refuse_before_expensive_checks(prepare, monkeypatch):
    _, record, other, *_ = prepare()
    snapshots = []
    monkeypatch.setattr(inventory, "_snapshot_page", snapshots.append)
    for options in (
        {"max_pages": 1},
        {"max_pages": True},
        {"max_bytes": 2 * len(record.png) - 1},
        {"max_bytes": 0},
        {"max_bytes": True},
    ):
        with pytest.raises(ValueError, match=_FAILURE):
            _prepare((record, other), **options)
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare([record])
    monkeypatch.setattr(inventory, "_MAX_PNG_BYTES", len(record.png) - 1)
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare((record,))
    assert snapshots == []


@pytest.mark.parametrize("end", (10.0, 40.1, float("inf"), float("nan"), 40))
def test_invalid_end_refuses(monkeypatch, end):
    monkeypatch.setattr(inventory, "monotonic", lambda: 10.0)
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare((), end=end)


def test_final_observation_enforces_original_end(prepare, monkeypatch):
    _, record, *_ = prepare()
    monkeypatch.setattr(inventory, "monotonic", lambda: 10.0)
    assert _prepare((record,), end=40.0)
    check = inventory._matches_page_png

    def observed_at_end(*args):
        matched = check(*args)
        monkeypatch.setattr(inventory, "monotonic", lambda: 40.0)
        return matched

    monkeypatch.setattr(inventory, "_matches_page_png", observed_at_end)
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare((record,), end=40.0)


@pytest.mark.parametrize("failure", (OSError("synthetic"), KeyboardInterrupt()))
def test_material_check_fault(prepare, monkeypatch, failure):
    _, record, *_ = prepare()

    def fault(*_args):
        raise failure

    monkeypatch.setattr(inventory, "_matches_page_png", fault)
    if isinstance(failure, KeyboardInterrupt):
        with pytest.raises(KeyboardInterrupt) as caught:
            _prepare((record,))
        assert caught.value is failure
    else:
        with pytest.raises(ValueError, match=_FAILURE) as caught:
            _prepare((record,))
        assert caught.value.__context__ is None
