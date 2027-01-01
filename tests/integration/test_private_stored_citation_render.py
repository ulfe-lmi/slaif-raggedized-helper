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
