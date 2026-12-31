"""Offline journey from retained synthetic scan pages to private ranked lookup."""

from contextlib import closing
from hashlib import sha256
from time import monotonic

import pytest

from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
from slaif_raggedized_helper.private_page_observation_store import publish_observation
from slaif_raggedized_helper.private_page_transcription import PageObservation
from slaif_raggedized_helper.private_page_transcription_output import PageTranscription
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.provenance_records import Grants, catalog, reader_allows
from slaif_raggedized_helper.schema import Capability, ModelIdentity, fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore, Source
from test_private_page_observation_journey import _PNG
from test_private_page_observation_reuse import _scope_fingerprint

_LINES = (
    ("  RAVEN flow 37 L/min  ", "Common plate"),
    ("IBIS pressure [unreadable]", "Common plate"),
)
_PURPOSE = "private visual lookup"


def _scan_pdf():
    def stream(data, fields=b""):
        return b"<< " + fields + b" /Length %d >>\nstream\n" % len(data) + data + b"\nendstream"

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >>",
        *(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1 1] /Contents 5 0 R "
          b"/Resources << /XObject << /Scan 6 0 R >> >> >>" for _ in range(2)),
        stream(b"q 1 0 0 1 0 0 cm /Scan Do Q"),
        stream(b"\x00", b"/Type /XObject /Subtype /Image /Width 1 /Height 1 "
               b"/ColorSpace /DeviceGray /BitsPerComponent 8"),
    ]
    data = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f"{number} 0 obj\n".encode() + body + b"\nendobj\n")
    xref = len(data)
    data.extend(b"xref\n0 7\n0000000000 65535 f \n")
    for offset in offsets:
        data.extend(f"{offset:010d} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(data)


@pytest.fixture
def retained(tmp_path, monkeypatch):
    def unexpected_inference(*args, **kwargs):
        pytest.fail("the offline lookup test reached inference")

    monkeypatch.setattr(GatewayGenerator, "generate", unexpected_inference)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", unexpected_inference)
    monkeypatch.setattr(GatewayTransport, "post_json", unexpected_inference)

    approved = tmp_path / "approved"
    approved.mkdir()
    original = _scan_pdf()
    (approved / "scan.pdf").write_bytes(original)
    root = str(tmp_path / "store")
    source = Source(
        logical_id="synthetic-scan", relative_path="scan.pdf", display_uri="scan.pdf",
        corpus="scans", version="1", access_labels=("staff",), processing_approved=True,
        redistribution_rights="allowed", media_type="application/pdf", size=len(original),
        sha256=sha256(original).hexdigest(),
    )
    with closing(OriginalStore(root)) as store:
        public = store.admit(approved, source)
        narrower_source = source.model_copy(update={"access_labels": ("review", "staff")})
        narrow = store.admit(approved, narrower_source)
    assert public.revision_id != narrow.revision_id and public.blob == narrow.blob
    model = ModelIdentity(
        name="synthetic", adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT, Capability.VISION, Capability.JSON_MODE}),
    )
    records = []
    with closing(Store(root)) as store:
        for revision, number in ((public, 1), (public, 2), (narrow, 1)):
            scope, = catalog((revision,))
            binding = OriginalPageImageBinding(
                revision.revision_id, revision.blob, number, 1, 1, "synthetic-approved-raster",
                sha256(_PNG).hexdigest(),
            )
            work = PageWork(
                binding, model, fingerprint("synthetic-backend"),
                fingerprint("synthetic-projector"),
                fingerprint("synthetic-build"), _scope_fingerprint(scope),
            )
            request = build_page_transcription_request(
                binding, model=model, request_id=f"scan-{number}",
                max_output_tokens=32, deadline_seconds=1.0,
            )
            observation = PageObservation(
                binding, request.request_id, PageTranscription(_LINES[number - 1], number == 2),
                work.backend_fingerprint, model, work.projector_fingerprint,
                fingerprint(request.items[0].text), None,
            )
            records.append((publish_observation(store, work, observation), work, revision))
    return root, original, tuple(records)


def test_retained_scan_fixture_preconditions(retained):
    root, original, records = retained
    assert b"/Count 2" in original and b"/Subtype /Image" in original
    assert len({manifest for manifest, _, _ in records}) == 3
    assert len({page_work_key(work) for _, work, _ in records}) == 3
    for manifest, work, revision in records:
        end = monotonic() + 10.0
        with closing(OriginalStore._open_existing(root, end=end)) as store:
            exact, data = store.read_verified(revision.revision_id, max_bytes=4096)
        assert exact == revision and data == original

        def approved(candidate, cutoff):
            return candidate == work and cutoff == end

        dependency, blocks = read_reviewed_page_blocks(
            root, manifest, work, revision=revision, authorize=approved, end=end,
        )
        assert dependency.revision_id == revision.revision_id
        assert tuple(block.text for block in blocks) == _LINES[work.binding.page_number - 1]


def test_reviewed_scan_lookup(retained, monkeypatch):
    import bm25s

    from slaif_raggedized_helper.private_visual_lookup import (
        ReviewedPage,
        VisualHit,
        search_reviewed_pages,
    )

    root, original, records = retained
    first, second, narrow = pages = tuple(ReviewedPage(*record) for record in records)
    staff = Grants(schema_version=1, corpora=("scans",), versions=("1",), labels=("staff",))
    wider = staff.model_copy(update={"labels": ("staff", "review")})
    denied = staff.model_copy(update={"labels": ()})
    reviewed = {(p.manifest_id, page_work_key(p.work), _PURPOSE) for p in pages}
    load = Store.load
    loads = []
    authority = []

    def track_load(store, locator):
        loads.append(locator)
        return load(store, locator)

    monkeypatch.setattr(Store, "load", track_load)

    def lookup(query, candidates, grants, eligible):
        end = monotonic() + 10.0

        def authorize(current, cutoff):
            assert current == eligible and cutoff == end
            authority.append(tuple(page.manifest_id for page in current))
            with closing(OriginalStore._open_existing(root, end=cutoff)) as store:
                for page in current:
                    scope, = catalog((page.revision,))
                    exact, data = store.read_verified(page.revision.revision_id, max_bytes=4096)
                    review = (page.manifest_id, page_work_key(page.work), _PURPOSE)
                    if (
                        exact != page.revision or data != original
                        or page.work.scope_fingerprint != _scope_fingerprint(scope)
                        or not reader_allows(scope, grants) or review not in reviewed
                    ):
                        return False
            return True

        return search_reviewed_pages(
            root, candidates, query, grants=grants, authorize=authorize, end=end,
        )

    assert lookup("raven", pages, denied, ()) == ()
    assert loads == authority == []
    eligible = (first, second)
    baseline, = lookup("raven", eligible, staff, eligible)
    loads.clear()
    with_excluded, = lookup("raven", pages, staff, eligible)
    assert with_excluded == baseline
    assert loads == [first.manifest_id, second.manifest_id]
    assert authority and set(authority) == {(first.manifest_id, second.manifest_id)}
    other, = lookup("ibis", pages, staff, eligible)

    for hit, page in ((with_excluded, first), (other, second)):
        number = page.work.binding.page_number
        assert type(hit) is VisualHit
        assert (hit.page_number, hit.revision_id, hit.image_id) == (
            number, page.revision.revision_id, page.work.binding.image_ref.image_id,
        )
        assert hit.manifest_id == page.manifest_id and hit.work_key == page_work_key(page.work)
        assert hit.scope == catalog((page.revision,))[0]
        assert tuple(block.text for block in hit.blocks) == _LINES[number - 1]
        assert tuple(block.anchor for block in hit.blocks) == (
            f"page:{number}:line:1", f"page:{number}:line:2",
        )
        for block in hit.blocks:
            assert block.origin == "visual_transcription" and block.page_ref == f"page:{number}"
            assert block.extraction_id == hit.extraction_id and block.uncertainty
        assert type(hit.score) is float and hit.score > 0
    assert other.blocks[0].uncertainty.endswith("with unreadable material")

    tied = lookup("raven", pages, wider, pages)
    reversed_pages = tuple(reversed(pages))
    assert tied == lookup("raven", reversed_pages, wider, reversed_pages)
    assert len(tied) == 2 and tied[0].score == tied[1].score
    assert tuple(hit.revision_id for hit in tied) == tuple(sorted(
        (first.revision.revision_id, narrow.revision.revision_id)
    ))

    get_scores = bm25s.BM25.get_scores
    scored = []

    def withdraw_after_scoring(scorer, *args, **kwargs):
        scores = get_scores(scorer, *args, **kwargs)
        scored.append(True)
        reviewed.discard((second.manifest_id, page_work_key(second.work), _PURPOSE))
        return scores

    monkeypatch.setattr(bm25s.BM25, "get_scores", withdraw_after_scoring)
    with pytest.raises(ValueError) as caught:
        lookup("raven", pages, staff, eligible)
    assert scored and caught.value.__cause__ is caught.value.__context__ is None
