"""Stored-original rendering with synthetic process output and real PNG admission."""

from contextlib import closing
from hashlib import sha256
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import private_page_render as render
from slaif_raggedized_helper.private_online_page_inventory import prepare_stored_page_inventory
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore, Source
from test_pdf_extraction_composition import tiny_pdf

_TOOL = "a" * 64
_RUNTIME = "b" * 64
# Two black pixels in one non-interlaced RGB row.
_PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000020000000108020000007b40e8"
    "dd0000000b49444154789c636000030000070001b286acf40000000049454e44"
    "ae426082"
)
_FAILURE = "^private stored citation render unavailable$"


@pytest.fixture
def stored(tmp_path):
    approved = tmp_path / "approved"
    approved.mkdir(mode=0o700)
    pdf = tiny_pdf(pages=2)
    (approved / "page.pdf").write_bytes(pdf)
    root = tmp_path / "store"
    with closing(OriginalStore(root)) as store:
        revisions = {
            name: store.admit(
                approved,
                Source(
                    logical_id=name, relative_path="page.pdf", display_uri="page.pdf",
                    corpus="manuals", access_labels=("staff",), processing_approved=True,
                    redistribution_rights=rights, media_type=media, size=len(pdf),
                    sha256=sha256(pdf).hexdigest(), version="v1",
                ),
            )
            for name, rights, media in (
                ("allowed", "allowed", "application/pdf"),
                ("peer", "allowed", "application/pdf"),
                ("prohibited", "prohibited", "application/pdf"),
                ("unknown", "unknown", "application/pdf"),
                ("text", "allowed", "text/plain"),
            )
        }
    return str(root), revisions, pdf


def _render(root, revision, page=2, **overrides):
    options = dict(tool_sha256=_TOOL, runtime_sha256=_RUNTIME, end=monotonic() + 10)
    return render.render_stored_citation_page(root, revision, page, **(options | overrides))


def _dormant(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unexpected operation")


def test_exact_render_binding_is_admitted_by_stored_inventory(stored, monkeypatch):
    root, revisions, pdf = stored
    revision = revisions["allowed"]
    end = monotonic() + 10
    real_read = OriginalStore.read_verified
    stores = []
    calls = []

    def read(store, revision_id, *, max_bytes):
        assert store._existing and store._end is end
        assert revision_id == revision.revision_id and max_bytes == 2_000_000
        stores.append(store)
        return real_read(store, revision_id, max_bytes=max_bytes)

    def process(body, page, *, tool_sha256, end):
        assert stores[-1]._closed and not stores[-1]._pending
        calls.append((body, page, tool_sha256, end))
        return _PNG

    monkeypatch.setattr(OriginalStore, "read_verified", read)
    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", process)
    pair = _render(root, revision.revision_id, end=end)
    repeated = _render(root, revision.revision_id, end=end)
    tool_change, _ = _render(root, revision.revision_id, end=end, tool_sha256="c" * 64)
    runtime_change, _ = _render(root, revision.revision_id, end=end, runtime_sha256="d" * 64)
    binding, png = pair
    assert repeated == pair and png is _PNG
    assert calls == [(pdf, 2, pin, end) for pin in (_TOOL, _TOOL, "c" * 64, _TOOL)]
    assert all(call[-1] is end for call in calls)
    assert binding.source_revision == revision.revision_id
    assert binding.original_sha256 == revision.blob == sha256(pdf).hexdigest()
    assert (binding.page_number, binding.width, binding.height) == (2, 2, 1)
    assert binding.png_sha256 == sha256(_PNG).hexdigest()
    assert binding.renderer_fingerprint == fingerprint({
        "kind": "stored-citation-page-render", "version": 1,
        "tool": "poppler-pdftoppm", "tool_sha256": _TOOL, "runtime_sha256": _RUNTIME,
        "dpi": 72, "page_mode": "single-full-page", "output": "png-rgb8-noninterlaced",
    })
    variants = (binding, tool_change, runtime_change)
    assert len({item.renderer_fingerprint for item in variants}) == 3
    assert len({item.image_ref.image_id for item in variants}) == 3
    inventory = prepare_stored_page_inventory(
        root, (pair,), max_pages=1, max_bytes=len(png), end=end,
    )
    record = inventory.lookup(binding.image_ref.image_id)
    assert record.revision == revision and record.binding == binding and record.png is png


@pytest.mark.parametrize("kind", ["prohibited", "unknown", "text"])
def test_equal_original_bytes_preserve_revision_rights_and_type(stored, monkeypatch, kind):
    root, revisions, _ = stored
    assert revisions[kind].blob == revisions["allowed"].blob
    assert revisions[kind].revision_id != revisions["allowed"].revision_id
    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", _dormant)
    with pytest.raises(ValueError, match=_FAILURE):
        _render(root, revisions[kind].revision_id)


@pytest.mark.parametrize("field,value", [
    ("root", Path("/synthetic")), ("root", "/"), ("root", "relative"),
    ("revision", "sha256:" + "A" * 64),
    ("page", True), ("page", 0), ("page", 33),
    ("tool_sha256", "A" * 64), ("tool_sha256", b"a" * 64),
    ("runtime_sha256", "b" * 63), ("runtime_sha256", "g" * 64),
    ("end", float("inf")), ("end", 0.0), ("end", 10 ** 30.0),
])
def test_bad_arguments_refuse_before_open(monkeypatch, field, value):
    monkeypatch.setattr(OriginalStore, "_open_existing", _dormant)
    options = dict(
        root="/synthetic/store", revision="sha256:" + "1" * 64, page=2,
    )
    options[field] = value
    with pytest.raises(ValueError, match=_FAILURE):
        _render(**options)


def test_missing_root_remains_absent(tmp_path, monkeypatch):
    root = tmp_path / "missing"
    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", _dormant)
    with pytest.raises(ValueError, match=_FAILURE):
        _render(str(root), "sha256:" + "1" * 64)
    assert not root.exists()


def test_changed_stored_original_refuses_before_render(stored, monkeypatch):
    root, revisions, pdf = stored
    revision = revisions["allowed"]
    blob = Path(root) / "blobs" / revision.blob
    blob.chmod(0o600)
    blob.write_bytes(bytes([pdf[0] ^ 1]) + pdf[1:])
    blob.chmod(0o400)
    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", _dormant)
    with pytest.raises(ValueError, match=_FAILURE):
        _render(root, revision.revision_id)


def test_invalid_png_returns_fixed_refusal(stored, monkeypatch):
    root, revisions, _ = stored
    broken = _PNG[:-1] + bytes([_PNG[-1] ^ 1])
    monkeypatch.setattr(
        render.private_page_render_process, "render_page_bytes", lambda *a, **k: broken,
    )
    with pytest.raises(ValueError, match=_FAILURE) as caught:
        _render(root, revisions["allowed"].revision_id)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("phase", ["close", "render", "validate"])
def test_original_cutoff_prevents_page_release(stored, monkeypatch, phase):
    root, revisions, _ = stored
    end = monotonic() + 10
    real_close = OriginalStore.close
    real_validate = render.private_page_render_png.validate_rendered_png
    closed = []

    def expire():
        monkeypatch.setattr(render, "monotonic", lambda: end)

    def close(store):
        real_close(store)
        closed.append(store)
        if phase == "close":
            expire()

    def process(*args, **kwargs):
        assert phase != "close" and kwargs["end"] is end
        if phase == "render":
            expire()
        return _PNG

    def validate(png, **kwargs):
        assert phase == "validate" and kwargs["end"] is end
        result = real_validate(png, **kwargs)
        expire()
        return result

    monkeypatch.setattr(OriginalStore, "close", close)
    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", process)
    monkeypatch.setattr(render.private_page_render_png, "validate_rendered_png", validate)
    with pytest.raises(ValueError, match=_FAILURE):
        _render(root, revisions["allowed"].revision_id, end=end)
    assert len(closed) == 1 and closed[0]._closed


@pytest.mark.parametrize("interrupt", [False, True])
def test_close_fault_blocks_render_and_preserves_read_interruption(stored, monkeypatch, interrupt):
    root, revisions, _ = stored
    fault = KeyboardInterrupt("synthetic non-authoritative marker")
    real_close = OriginalStore.close
    closed = []

    def close(store):
        real_close(store)
        closed.append(store)
        raise OSError("synthetic cleanup fault")

    def read(*args, **kwargs):
        raise fault

    monkeypatch.setattr(OriginalStore, "close", close)
    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", _dormant)
    if interrupt:
        monkeypatch.setattr(OriginalStore, "read_verified", read)
        with pytest.raises(KeyboardInterrupt) as caught:
            _render(root, revisions["allowed"].revision_id)
        assert caught.value is fault
    else:
        with pytest.raises(ValueError, match=_FAILURE) as caught:
            _render(root, revisions["allowed"].revision_id)
        assert caught.value.__cause__ is caught.value.__context__ is None
    assert len(closed) == 1 and closed[0]._closed


def _inventory(root, pages, **overrides):
    options = dict(
        max_pages=32, max_bytes=32 * len(_PNG), tool_sha256=_TOOL,
        runtime_sha256=_RUNTIME, end=monotonic() + 10,
    )
    return render.prepare_rendered_page_inventory(root, pages, **(options | overrides))


def test_inventory_groups_render_reads_and_revalidates_exact_order(stored, monkeypatch):
    root, revisions, pdf = stored
    first = revisions["allowed"]
    peer = revisions["peer"]
    assert first.blob == peer.blob and first != peer
    pages = ((first.revision_id, 2), (peer.revision_id, 2), (first.revision_id, 1))
    end = monotonic() + 10
    real_read = OriginalStore.read_verified
    real_close = OriginalStore.close
    events = []
    opened = []
    pairs = []

    def read(store, revision_id, *, max_bytes):
        assert store._end is end and max_bytes == 2_000_000
        opened.append(store)
        events.append(("read", revision_id))
        return real_read(store, revision_id, max_bytes=max_bytes)

    def close(store):
        real_close(store)
        assert store._closed and not store._pending
        events.append(("close", store))

    def process(body, page, *, tool_sha256, end):
        assert body == pdf and tool_sha256 == _TOOL and end is cutoff
        assert all(store._closed for store in opened)
        events.append(("render", page))
        return _PNG

    def handoff(path, items, *, max_pages, max_bytes, end):
        assert (path, max_pages, max_bytes) == (root, 3, 3 * len(_PNG))
        assert end is cutoff and all(store._closed for store in opened)
        keys = tuple((binding.source_revision, binding.page_number) for binding, _ in items)
        assert keys == pages
        events.append(("handoff",))
        pairs.extend(items)
        return prepare_stored_page_inventory(
            path, items, max_pages=max_pages, max_bytes=max_bytes, end=end,
        )

    cutoff = end
    monkeypatch.setattr(OriginalStore, "read_verified", read)
    monkeypatch.setattr(OriginalStore, "close", close)
    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", process)
    monkeypatch.setattr(render, "prepare_stored_page_inventory", handoff)
    inventory = _inventory(root, pages, max_pages=3, max_bytes=3 * len(_PNG), end=end)

    assert events[:8] == [
        ("read", first.revision_id), ("close", opened[0]), ("render", 2), ("render", 1),
        ("read", peer.revision_id), ("close", opened[1]), ("render", 2), ("handoff",),
    ]
    assert len(opened) == 2 and len(events) == 9
    assert events[-1][0] == "close" and events[-1][1] not in opened
    image_ids = {binding.image_ref.image_id for binding, _ in pairs}
    assert len(image_ids) == 3
    for binding, png in pairs:
        record = inventory.lookup(binding.image_ref.image_id)
        assert record.binding == binding and record.png is png is _PNG
        assert record.revision.revision_id == binding.source_revision
        assert record.binding.original_sha256 == first.blob


@pytest.mark.parametrize(("field", "value"), [
    ("pages", ()), ("pages", [("sha256:" + _TOOL, 1)]),
    ("pages", (["sha256:" + _TOOL, 1],)),
    ("pages", (("sha256:" + _TOOL, 1, 2),)),
    ("pages", (("sha256:" + _TOOL, 1),) * 2),
    ("pages", tuple(("sha256:" + _TOOL, n) for n in range(1, 33)) + (("sha256:" + _RUNTIME, 1),)),
    ("pages", (("sha256:" + _TOOL, 1), ("sha256:invalid", 2))),
    ("pages", (("sha256:" + _TOOL, True),)), ("pages", (("sha256:" + _TOOL, 33),)),
    ("root", "relative"), ("root", Path("/synthetic")), ("max_pages", 0), ("max_pages", True),
    ("max_pages", 1.0), ("max_bytes", 0), ("max_bytes", False), ("max_bytes", 100.0),
    ("tool_sha256", "invalid"), ("runtime_sha256", "invalid"),
    ("end", float("nan")), ("end", 0.0), ("end", 10 ** 30.0),
])
def test_bad_inventory_arguments_refuse_before_open(monkeypatch, field, value):
    monkeypatch.setattr(OriginalStore, "_open_existing", _dormant)
    options = dict(root="/synthetic/store", pages=(("sha256:" + _TOOL, 1),))
    options[field] = value
    with pytest.raises(ValueError, match=_FAILURE) as caught:
        _inventory(**options)
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_inventory_count_cap_refuses_before_open(monkeypatch):
    monkeypatch.setattr(OriginalStore, "_open_existing", _dormant)
    pages = (("sha256:" + _TOOL, 1), ("sha256:" + _TOOL, 2))
    with pytest.raises(ValueError, match=_FAILURE):
        _inventory("/synthetic/store", pages, max_pages=1)


@pytest.mark.parametrize(("extra", "expected"), [(0, [1]), (len(_PNG) - 1, [1, 2])])
def test_inventory_aggregate_cap_stops_before_more_work(stored, monkeypatch, extra, expected):
    root, revisions, _ = stored
    revision = revisions["allowed"].revision_id
    pages = ((revision, 1), (revision, 2), (revisions["peer"].revision_id, 1))
    calls = []
    validated = []
    real_validate = render.private_page_render_png.validate_rendered_png

    def process(pdf, page, **kwargs):
        calls.append(page)
        return _PNG

    def validate(png, *, end):
        validated.append(png)
        return real_validate(png, end=end)

    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", process)
    monkeypatch.setattr(render.private_page_render_png, "validate_rendered_png", validate)
    monkeypatch.setattr(render, "prepare_stored_page_inventory", _dormant)
    with pytest.raises(ValueError, match=_FAILURE):
        _inventory(root, pages, max_bytes=len(_PNG) + extra)
    assert calls == expected and validated == [_PNG]


def test_inventory_missing_later_page_releases_no_partial_result(stored, monkeypatch):
    root, revisions, _ = stored
    revision = revisions["allowed"].revision_id
    calls = []

    def process(pdf, page, **kwargs):
        calls.append(page)
        if page == 3:
            raise OSError("the synthetic renderer reported an absent page")
        return _PNG

    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", process)
    monkeypatch.setattr(render, "prepare_stored_page_inventory", _dormant)
    with pytest.raises(ValueError, match=_FAILURE) as caught:
        _inventory(root, ((revision, 1), (revision, 3), (revision, 2)))
    assert calls == [1, 3]
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("kind", ["prohibited", "unknown", "text"])
def test_inventory_denied_revision_releases_no_partial_result(stored, monkeypatch, kind):
    root, revisions, _ = stored
    calls = []

    def process(pdf, page, **kwargs):
        calls.append(page)
        return _PNG

    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", process)
    monkeypatch.setattr(render, "prepare_stored_page_inventory", _dormant)
    with pytest.raises(ValueError, match=_FAILURE):
        _inventory(root, ((revisions["allowed"].revision_id, 1),
                          (revisions[kind].revision_id, 2)))
    assert calls == [1]


@pytest.mark.parametrize("phase", ["render", "handoff"])
def test_inventory_cutoff_prevents_more_work_or_final_release(stored, monkeypatch, phase):
    root, revisions, _ = stored
    revision = revisions["allowed"].revision_id
    end = monotonic() + 10
    events = []

    def expire():
        monkeypatch.setattr(render, "monotonic", lambda: end)

    def process(pdf, page, **kwargs):
        assert kwargs["end"] is end
        events.append(page)
        if phase == "render":
            expire()
        return _PNG

    def handoff(*args, **kwargs):
        assert phase == "handoff" and kwargs["end"] is end
        result = prepare_stored_page_inventory(*args, **kwargs)
        events.append("handoff")
        expire()
        return result

    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", process)
    monkeypatch.setattr(render, "prepare_stored_page_inventory", handoff)
    with pytest.raises(ValueError, match=_FAILURE):
        _inventory(root, ((revision, 1), (revision, 2)), end=end)
    assert events == ([1] if phase == "render" else [1, 2, "handoff"])


def test_inventory_close_fault_preserves_read_interruption(stored, monkeypatch):
    root, revisions, _ = stored
    fault = KeyboardInterrupt("synthetic non-authoritative marker")
    real_close = OriginalStore.close
    closed = []

    def read(*args, **kwargs):
        raise fault

    def close(store):
        real_close(store)
        closed.append(store)
        raise OSError("synthetic cleanup fault")

    monkeypatch.setattr(OriginalStore, "read_verified", read)
    monkeypatch.setattr(OriginalStore, "close", close)
    monkeypatch.setattr(render.private_page_render_process, "render_page_bytes", _dormant)
    monkeypatch.setattr(render, "prepare_stored_page_inventory", _dormant)
    with pytest.raises(KeyboardInterrupt) as caught:
        _inventory(root, ((revisions["allowed"].revision_id, 1),))
    assert caught.value is fault and len(closed) == 1 and closed[0]._closed
