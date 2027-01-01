"""Citation reopen evidence with a synthetic PDF and selected policy."""

import hashlib
import json
import struct
import time
import zlib
from dataclasses import replace
from functools import partial

import pytest
from test_pdf_extraction_composition import tiny_pdf
from test_private_source_read import (
    OPERATIONS_SRC,
    PRINCIPAL_ID,
    SUPPLIED,
    VERIFIER,
    _install_policy,
    _publish_selection,
    _reader,
)

from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.private_online_page_read import (
    OriginalPageReadRecord,
    read_original_page,
)
from slaif_raggedized_helper.provenance_records import admit_record, catalog
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest
from slaif_raggedized_helper.source_evidence import _json


def _tiny_png():
    def chunk(kind, contents):
        return (
            struct.pack(">I", len(contents))
            + kind
            + contents
            + struct.pack(">I", zlib.crc32(kind + contents))
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(b"\x00\xff"))
        + chunk(b"IEND", b"")
    )


@pytest.fixture
def prepare(tmp_path, monkeypatch):
    store = OriginalStore(tmp_path / "originals")

    def make(*, rights="allowed", principal_corpus="a"):
        pdf = tiny_pdf()
        digest = hashlib.sha256(pdf).hexdigest()
        inputs = tmp_path / "inputs"
        inputs.mkdir(mode=0o700)
        (inputs / "synthetic.pdf").write_bytes(pdf)
        source = {
            "logical_id": "doc-a",
            "relative_path": "synthetic.pdf",
            "display_uri": "synthetic.pdf",
            "corpus": "a",
            "access_labels": ["shared"],
            "processing_approved": True,
            "redistribution_rights": rights,
            "media_type": "application/pdf",
            "size": len(pdf),
            "sha256": digest,
            "version": "v1",
        }
        manifest = parse_manifest(_json({
            "schema_version": 1,
            "sources": [source, dict(source, logical_id="doc-b", corpus="b")],
        }))
        revision, other_revision = [store.admit(inputs, item) for item in manifest.sources]
        png = _tiny_png()

        def page_record(revision):
            (scope,) = catalog((revision,))
            binding = OriginalPageImageBinding(
                revision.revision_id, digest, 1, 1, 1, "synthetic", hashlib.sha256(png).hexdigest()
            )
            return OriginalPageReadRecord(
                revision, scope.document_id, _json(scope.model_dump(mode="json")), binding, png
            )

        record = page_record(revision)
        scope_digest = fingerprint({
            "kind": "embedding-source-scope-v1", "scope": json.loads(record.scope_bytes)
        })[7:]
        root, payload = _install_policy(
            tmp_path,
            "policy",
            [(PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, (principal_corpus,), ("v1",), ("shared",))],
            [(record.document_id, [(revision.revision_id, scope_digest)])],
        )
        _publish_selection(root, 1, payload)
        reader = _reader(root)
        events = []
        real_read = OriginalStore.read_verified
        real_select = reader.read_selection

        def observe(**kwargs):
            events.append("selection")
            return real_select(**kwargs)

        def read(instance, revision_id, *, max_bytes):
            events.append("original")
            assert instance is store and revision_id == revision.revision_id
            assert max_bytes == len(pdf)
            result = real_read(instance, revision_id, max_bytes=max_bytes)
            assert result == (revision, pdf)
            return result

        monkeypatch.setattr(reader, "read_selection", observe)
        monkeypatch.setattr(OriginalStore, "read_verified", read)
        reopen = partial(
            read_original_page,
            image_id=record.binding.image_ref.image_id,
            supplied_bytes=SUPPLIED,
            reader=reader,
            restrictions=None,
            end=time.monotonic() + 20.0,
            originals=store,
            record=record,
            max_bytes=len(png),
        )
        return reopen, record, page_record(other_revision), events, root, payload

    try:
        yield make
    finally:
        store.close()


def test_exact_page_reopens(prepare):
    reopen, record, _, events, *_ = prepare()
    assert reopen() is record.png
    assert events[-3:] == ["selection", "original", "selection"]
    assert events.count("original") == 1
    assert record.binding.png_sha256 not in repr(record)


def test_wrong_id_material_and_cap_refuse_before_original(prepare):
    reopen, record, _, events, *_ = prepare()
    assert reopen(image_id="0" * 64) is None
    assert reopen(max_bytes=len(record.png) - 1) is None
    assert events == []
    for wrong in (b"\x00" + record.png[1:], record.png[:-1] + b"\x00"):
        assert reopen(record=replace(record, png=wrong)) is None
    wrong_shape = replace(record.binding, width=2)
    assert reopen(image_id=wrong_shape.image_ref.image_id,
                  record=replace(record, binding=wrong_shape)) is None
    assert "original" not in events


def test_restrictions_and_absent_principal_refuse_before_original(prepare):
    reopen, _, _, events, *_ = prepare()
    restrictions = admit_record(
        "Restrictions", {"schema_version": 1, "corpora": ["b"], "versions": ["v1"]}
    )
    assert reopen(restrictions=restrictions) is None
    assert reopen(supplied_bytes=b"") is None
    assert "original" not in events


def test_unrelated_principal_refuses_before_original(prepare):
    reopen, _, _, events, *_ = prepare(principal_corpus="b")
    assert reopen() is None
    assert "original" not in events


@pytest.mark.parametrize("rights", ["prohibited", "unknown"])
def test_redistribution_must_be_explicit(prepare, rights):
    reopen, _, _, events, *_ = prepare(rights=rights)
    assert reopen() is None
    assert "original" not in events


def test_identical_original_under_different_authority_refuses(prepare):
    reopen, record, other, events, *_ = prepare()
    assert record.binding.original_sha256 == other.binding.original_sha256
    assert reopen(image_id=other.binding.image_ref.image_id, record=other) is None
    assert "original" not in events


def test_selection_change_during_verified_read_refuses(prepare, monkeypatch):
    reopen, _, _, events, root, payload = prepare()
    read = OriginalStore.read_verified

    def changed(*args, **kwargs):
        result = read(*args, **kwargs)
        _publish_selection(root, 2, payload)
        return result

    monkeypatch.setattr(OriginalStore, "read_verified", changed)
    assert reopen() is None
    assert events[-3:] == ["selection", "original", "selection"]


def test_expired_end_refuses_before_original(prepare):
    reopen, _, _, events, *_ = prepare()
    assert reopen(end=time.monotonic() - 1.0) is None
    assert events == []


@pytest.mark.parametrize("failure", [OSError(), KeyboardInterrupt()])
def test_original_read_failure_preserves_interruption(prepare, monkeypatch, failure):
    reopen, _, _, _, *_ = prepare()

    def fault(*args, **kwargs):
        raise failure

    monkeypatch.setattr(OriginalStore, "read_verified", fault)
    if isinstance(failure, KeyboardInterrupt):
        with pytest.raises(KeyboardInterrupt) as caught:
            reopen()
        assert caught.value is failure
    else:
        assert reopen() is None
