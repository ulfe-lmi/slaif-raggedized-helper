"""Existing-only inventory preparation from synthetic approved originals."""

import hashlib
import json
import time
from dataclasses import replace

import pytest
from test_pdf_extraction_composition import tiny_pdf
from test_private_online_page_read import _tiny_png

from slaif_raggedized_helper import private_online_page_inventory as inventory
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.source_admission import OriginalStore, Source

_FAILURE = "^private page inventory unavailable$"


@pytest.fixture
def stored(tmp_path):
    def make(*, rights="allowed", media_type="application/pdf"):
        approved = tmp_path / "approved"
        approved.mkdir(mode=0o700)
        pdf = tiny_pdf(pages=2)
        (approved / "synthetic.pdf").write_bytes(pdf)
        digest = hashlib.sha256(pdf).hexdigest()
        root = tmp_path / "originals"
        store = OriginalStore(root)
        try:
            revisions = tuple(
                store.admit(
                    approved,
                    Source(
                        logical_id="doc-" + label,
                        relative_path="synthetic.pdf",
                        display_uri="synthetic.pdf",
                        corpus="manuals",
                        access_labels=(label,),
                        processing_approved=True,
                        redistribution_rights=rights,
                        media_type=media_type,
                        size=len(pdf),
                        sha256=digest,
                        version="v1",
                    ),
                )
                for label in ("alpha", "beta")
            )
        finally:
            store.close()
        png = _tiny_png()
        pairs = tuple(
            (
                OriginalPageImageBinding(
                    revision.revision_id, digest, page, 1, 1,
                    "synthetic", hashlib.sha256(png).hexdigest(),
                ),
                png,
            )
            for revision, page in ((revisions[0], 1), (revisions[0], 2), (revisions[1], 1))
        )
        return root, revisions, pairs

    return make


def _prepare(root, pages, **overrides):
    options = dict(max_pages=4, max_bytes=1024, end=time.monotonic() + 10.0)
    return inventory.prepare_stored_page_inventory(str(root), pages, **(options | overrides))


def test_exact_pages_and_distinct_scopes_inspect_once(stored, monkeypatch):
    root, revisions, pairs = stored()
    inspected = []
    real_inspect = OriginalStore.inspect

    def inspect(store, revision_id):
        assert store._existing
        inspected.append(revision_id)
        return real_inspect(store, revision_id)

    monkeypatch.setattr(OriginalStore, "inspect", inspect)
    result = _prepare(root, pairs, max_pages=3, max_bytes=sum(len(png) for _, png in pairs))
    assert inspected == [revision.revision_id for revision in revisions]
    assert revisions[0].blob == revisions[1].blob
    assert len({binding.image_ref.image_id for binding, _ in pairs}) == 3
    for (binding, png), revision in zip(pairs, (revisions[0], *revisions), strict=True):
        page = result.lookup(binding.image_ref.image_id)
        assert page.binding == binding and page.png is png
        assert page.revision == revision
        assert page.document_id == revision.source.logical_id
        assert json.loads(page.scope_bytes) == {
            "schema_version": 1,
            "document_id": revision.source.logical_id,
            "revision_id": revision.revision_id,
            "corpus": "manuals",
            "version": "v1",
            "labels": list(revision.source.access_labels),
            "processing_approved": True,
            "redistribution_rights": "allowed",
        }


@pytest.mark.parametrize("kind", ["original", "png", "dimensions", "duplicate"])
def test_mismatched_page_material_refuses(stored, kind):
    root, _, pairs = stored()
    binding, png = pairs[0]
    if kind == "duplicate":
        bad = (pairs[0], pairs[0])
    else:
        changes = {
            "original": {"original_sha256": "0" * 64},
            "png": {"png_sha256": "0" * 64},
            "dimensions": {"width": 2},
        }
        bad = ((replace(binding, **changes[kind]), png),)
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare(root, bad)


def test_changed_original_refuses(stored):
    root, revisions, pairs = stored()
    blob = root / "blobs" / revisions[0].blob
    blob.chmod(0o600)
    raw = blob.read_bytes()
    blob.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
    blob.chmod(0o400)
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare(root, pairs)


@pytest.mark.parametrize("options", [
    {"rights": "prohibited"}, {"rights": "unknown"}, {"media_type": "text/plain"}
])
def test_unapproved_release_material_refuses(stored, options):
    root, _, pairs = stored(**options)
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare(root, pairs)


def test_missing_root_stays_missing(stored):
    root, _, pairs = stored()
    absent = root.with_name("absent")
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare(absent, pairs)
    assert not absent.exists()


def test_caps_and_malformed_inputs_refuse_before_open(stored, monkeypatch):
    root, _, pairs = stored()
    binding, png = pairs[0]

    def unexpected(*args, **kwargs):
        pytest.fail("store opened before input admission")

    monkeypatch.setattr(OriginalStore, "_open_existing", unexpected)
    for malformed in (
        (), list(pairs), ((binding,),), ([binding, png],), ((object(), png),),
        ((binding, bytearray(png)),), ((binding, png[:32]),),
        ((object.__new__(OriginalPageImageBinding), png),),
    ):
        with pytest.raises(ValueError, match=_FAILURE):
            _prepare(root, malformed)
    for limits in (
        {"max_pages": True}, {"max_bytes": True}, {"max_pages": 2}, {"max_bytes": 0},
        {"max_bytes": 3 * len(png) - 1}, {"end": 0.0}, {"end": float("inf")},
        {"end": time.monotonic() + 50.0}, {"end": 30},
    ):
        with pytest.raises(ValueError, match=_FAILURE):
            _prepare(root, pairs, **limits)
    with pytest.raises(ValueError, match=_FAILURE):
        inventory.prepare_stored_page_inventory(
            root, pairs, max_pages=4, max_bytes=1024, end=time.monotonic() + 10.0,
        )


@pytest.mark.parametrize("cut", ["inspect", "close"])
def test_expiry_preserves_cutoff_and_closes_store(stored, monkeypatch, cut):
    root, _, pairs = stored()
    end = time.monotonic() + 10.0
    inspected = []
    closed = []
    real_inspect = OriginalStore.inspect
    real_close = OriginalStore.close

    def inspect(store, revision_id):
        assert store._end == end
        inspected.append(revision_id)
        result = real_inspect(store, revision_id)
        if cut == "inspect":
            monkeypatch.setattr(inventory, "monotonic", lambda: end)
        return result

    def close(store):
        real_close(store)
        closed.append(store)
        if cut == "close":
            monkeypatch.setattr(inventory, "monotonic", lambda: end)

    monkeypatch.setattr(OriginalStore, "inspect", inspect)
    monkeypatch.setattr(OriginalStore, "close", close)
    with pytest.raises(ValueError, match=_FAILURE):
        _prepare(root, pairs, end=end)
    assert len(inspected) == (1 if cut == "inspect" else 2)
    assert len(closed) == 1 and closed[0]._closed


@pytest.mark.parametrize("interrupt", [False, True])
def test_close_failure_preserves_inspection_interruption(stored, monkeypatch, interrupt):
    root, _, pairs = stored()
    closed = []
    stop = KeyboardInterrupt("synthetic interrupt")
    real_close = OriginalStore.close

    def close(store):
        real_close(store)
        closed.append(store)
        raise OSError("synthetic-non-authoritative-marker")

    def inspect(store, revision_id):
        raise stop

    monkeypatch.setattr(OriginalStore, "close", close)
    if interrupt:
        monkeypatch.setattr(OriginalStore, "inspect", inspect)
        with pytest.raises(KeyboardInterrupt) as caught:
            _prepare(root, pairs)
        assert caught.value is stop
    else:
        with pytest.raises(ValueError, match=_FAILURE) as caught:
            _prepare(root, pairs)
        assert caught.value.__cause__ is None and caught.value.__context__ is None
    assert len(closed) == 1 and closed[0]._closed
