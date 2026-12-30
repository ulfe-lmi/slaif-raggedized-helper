from contextlib import closing
from dataclasses import replace
from hashlib import sha256

import pytest

from slaif_raggedized_helper import derived_store, ingestion_store, pdf_extraction as pdf
from slaif_raggedized_helper import private_native_page_comparison as comparison
from slaif_raggedized_helper.ingestion_bundle import _json
from slaif_raggedized_helper.source_admission import OriginalStore
from test_ingestion_bundle_pdf_composition import build
from test_pdf_extraction_composition import configured_runtime, visual_pdf

REFUSAL = "^native page comparison refused$"


def native_pdf():
    # Helvetica 12 pt, distinct strings and baselines on two pages.
    first = b"BT /F1 12 Tf 50 700 Td (AAAA) Tj ET\n"
    second = b"BT /F1 12 Tf 90 600 Td (BBBBB) Tj ET\n"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >>",
        *(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 5 0 R >> >> /Contents %d 0 R >>" % content
            for content in (6, 7)
        ),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        *(
            b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"endstream"
            for stream in (first, second)
        ),
    ]
    data = b"%PDF-1.4\n"
    offsets = []
    for index, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data += b"%d 0 obj\n" % index + obj + b"\nendobj\n"
    xref = len(data)
    count = len(objects) + 1
    data += b"xref\n0 %d\n0000000000 65535 f \n" % count
    data += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    return data + b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        count, xref,
    )


def publish(path, data):
    originals, revision, item, metadata, members = build(path, data)
    with closing(originals):
        derived_path = path / "derived"
        derived_path.mkdir(mode=0o700)
        with derived_store.Store(derived_path) as derived:
            bundle_id = ingestion_store.publish(originals, derived, _json(metadata), members)
    assert item.revision == revision
    return bundle_id, item


@pytest.fixture(scope="module")
def published_native(tmp_path_factory):
    path = tmp_path_factory.mktemp("native-page")
    bundle_id, item = publish(path, native_pdf())
    return path, bundle_id, item


@pytest.fixture
def native_bundle(published_native):
    path, bundle_id, item = published_native
    with (
        closing(OriginalStore(path / "store")) as originals,
        derived_store.Store(path / "derived") as derived,
    ):
        yield originals, derived, bundle_id, item


def test_native_pages_match_authored_text_and_positions(native_bundle, monkeypatch):
    originals, derived, bundle_id, item = native_bundle
    producer_calls = []
    loaded_bundles = []
    run = pdf._run
    load = ingestion_store.load

    def track_run(*args):
        producer_calls.append(args[0])
        return run(*args)

    def track_load(originals, derived, selected):
        assert selected == bundle_id
        value = load(originals, derived, selected)
        loaded_bundles.append(value)
        return value

    monkeypatch.setattr(pdf, "_run", track_run)
    monkeypatch.setattr(ingestion_store, "load", track_load)
    loaded = ingestion_store.load(originals, derived, bundle_id)
    assert producer_calls == []
    result = comparison.verify_native_pages(
        originals, derived, bundle_id, configured_runtime(), policy=pdf.PdfPolicy()
    )

    assert result is loaded_bundles[1] and result == loaded
    assert len(producer_calls) == 1
    assert result.revision == item.revision and result.scope == item.scope
    assert originals.read_original(result.revision.revision_id) == native_pdf()
    assert result.status == "native_text"
    assert result.pages == ((1, "native_text"), (2, "native_text"))
    assert [(b.order, b.page_ref, b.anchor, b.text) for b in result.blocks] == [
        (0, "page:1", "page:1", "AAAA\n"),
        (1, "page:2", "page:2", "BBBBB\n"),
    ]
    assert result.blocks[0].geometry == pytest.approx((50.0, 697.516, 82.016, 709.516))
    assert result.blocks[1].geometry == pytest.approx((90.0, 597.516, 130.02, 609.516))
    assert len(result.receipts) == 3 * len(result.chunks) > 0
    assert all("layout heuristic" in b.uncertainty for b in result.blocks)


def test_mixed_visual_coverage_refuses_before_fresh_extraction(tmp_path, monkeypatch):
    bundle_id, item = publish(tmp_path, visual_pdf("vector"))
    with (
        closing(OriginalStore(tmp_path / "store")) as originals,
        derived_store.Store(tmp_path / "derived") as derived,
    ):
        loaded = ingestion_store.load(originals, derived, bundle_id)
        assert loaded.blocks == item.blocks and loaded.blocks
        assert loaded.pages == ((1, "visual_needed"),)
        assert loaded.status == "partial_visual_needed"
        monkeypatch.setattr(pdf, "extract", lambda *a, **k: pytest.fail("unexpected extraction"))
        with pytest.raises(comparison.NativePageComparisonError, match=REFUSAL):
            comparison.verify_native_pages(
                originals, derived, bundle_id, configured_runtime(), policy=pdf.PdfPolicy()
            )


def test_different_policy_definition_refuses_before_fresh_extraction(native_bundle, monkeypatch):
    originals, derived, bundle_id, item = native_bundle
    policy = pdf.PdfPolicy(wall_seconds=2)
    assert pdf.PdfPolicy() == policy and item.dependency.definition != policy.definition
    monkeypatch.setattr(pdf, "extract", lambda *a, **k: pytest.fail("unexpected extraction"))
    with pytest.raises(comparison.NativePageComparisonError, match=REFUSAL):
        comparison.verify_native_pages(
            originals, derived, bundle_id, configured_runtime(), policy=policy
        )


def test_consistent_stored_text_can_disagree_with_native_pages(tmp_path, monkeypatch):
    extract = pdf.extract

    def controlled(originals, revision_id, runtime):
        fresh = extract(originals, revision_id, runtime)
        first, second = fresh.blocks
        text = "CCCC\n"
        digest = sha256(text.encode()).hexdigest()
        block_id = pdf.block_fingerprint(
            revision_id, fresh.dependency.extraction_id, first.order, 1,
            digest, first.geometry, first.kind,
        )
        first = first.model_copy(update={"text": text, "text_sha256": digest, "block_id": block_id})
        return replace(fresh, blocks=(first, second))

    with monkeypatch.context() as patch:
        patch.setattr(pdf, "extract", controlled)
        bundle_id, _ = publish(tmp_path, native_pdf())
    with (
        closing(OriginalStore(tmp_path / "store")) as originals,
        derived_store.Store(tmp_path / "derived") as derived,
    ):
        loaded = ingestion_store.load(originals, derived, bundle_id)
        assert loaded.blocks[0].text == "CCCC\n"
        assert loaded.pages == ((1, "native_text"), (2, "native_text"))
        assert originals.read_original(loaded.revision.revision_id) == native_pdf()
        with pytest.raises(comparison.NativePageComparisonError, match=REFUSAL):
            comparison.verify_native_pages(
                originals, derived, bundle_id, configured_runtime(), policy=pdf.PdfPolicy()
            )


@pytest.mark.parametrize(
    "change",
    [
        "source", "scope", "dependency", "pages", "status", "geometry", "block_order",
        "block_uncertainty", "result_uncertainty",
    ],
)
def test_fresh_comparison_refuses_each_disagreement(native_bundle, monkeypatch, change):
    originals, derived, bundle_id, item = native_bundle
    policy = pdf.PdfPolicy()
    runtime = configured_runtime()
    first, second = item.blocks
    changes = {
        "source": {"revision": item.revision.model_copy(
            update={"source": item.revision.source.model_copy(update={"title": "Synthetic title"})}
        )},
        "scope": {"scope": item.scope.model_copy(update={"labels": ("different",)})},
        "dependency": {
            "dependency": item.dependency.model_copy(update={"definition": "different"}),
        },
        "pages": {"pages": item.pages[:1]},
        "status": {"status": "partial_visual_needed"},
        "geometry": {
            "blocks": (first.model_copy(update={"geometry": (0.0, 0.0, 1.0, 1.0)}), second),
        },
        "block_order": {"blocks": (second, first)},
        "block_uncertainty": {
            "blocks": (first.model_copy(update={"uncertainty": "different"}), second),
        },
        "result_uncertainty": {"uncertainty": "different"},
    }
    changed = replace(item, **changes[change])

    def controlled(source_store, revision_id, selected_runtime, *, policy):
        assert source_store is originals
        assert revision_id == item.revision.revision_id
        assert selected_runtime is runtime and policy.definition == item.dependency.definition
        return changed

    monkeypatch.setattr(pdf, "extract", controlled)
    with pytest.raises(comparison.NativePageComparisonError, match=REFUSAL):
        comparison.verify_native_pages(originals, derived, bundle_id, runtime, policy=policy)


def test_unavailable_producer_has_fixed_refusal(native_bundle, tmp_path):
    originals, derived, bundle_id, _ = native_bundle
    runtime = pdf.PdfRuntime(tmp_path / "missing-runtime", tmp_path / "missing-packages")
    with pytest.raises(comparison.NativePageComparisonError, match=REFUSAL) as refusal:
        comparison.verify_native_pages(
            originals, derived, bundle_id, runtime, policy=pdf.PdfPolicy()
        )
    assert refusal.value.__cause__ is None and refusal.value.__suppress_context__


@pytest.mark.parametrize("stage", [ingestion_store, pdf], ids=["load", "extract"])
def test_interruption_preserves_identity(native_bundle, monkeypatch, stage):
    originals, derived, bundle_id, _ = native_bundle
    interruption = KeyboardInterrupt("synthetic interruption")

    def interrupted(*args, **kwargs):
        raise interruption

    monkeypatch.setattr(stage, "load" if stage is ingestion_store else "extract", interrupted)
    with pytest.raises(KeyboardInterrupt) as observed:
        comparison.verify_native_pages(
            originals, derived, bundle_id, configured_runtime(), policy=pdf.PdfPolicy()
        )
    assert observed.value is interruption
