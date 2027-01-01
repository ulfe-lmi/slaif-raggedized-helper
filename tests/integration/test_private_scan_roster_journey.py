"""One image-only PDF through a checked roster and a separately authorized follow.

The fixture supplies synthetic PNG bytes and retained review records. The
test acts as the operator for pin publication and review approval. It passes
the checked revision bindings to the existing owned image route in-process.
"""

from hashlib import sha256
import json

import pytest

from slaif_raggedized_helper import chunking, ingestion_prepare
from slaif_raggedized_helper.ingestion_profile import Profile
from slaif_raggedized_helper.private_scan_roster import check_scan_roster, scan_roster_bytes
from slaif_raggedized_helper.private_scan_roster_sources import verify_scan_sources
from test_native_tokenizers import make_native
from test_pdf_extraction_composition import configured_runtime
from test_private_citation_source import _write_private
from test_private_scan_answer_journey import _PNG
from test_private_scan_owned_journey import (
    _follow,
    owned_scan,  # noqa: F401
    scan,  # noqa: F401
    serving,  # noqa: F401
)


def test_image_only_reviewed_roster_and_current_follow(owned_scan, tmp_path):  # noqa: F811
    session = owned_scan.serving
    end = session.end
    pages = (session.chosen, session.other)
    revision = pages[0].revision
    assert pages[1].revision == revision
    assert tuple(page.work.binding.page_number for page in pages) == (1, 2)

    # The real native preparer finds no text chunks for this exact PDF.
    # Its profile has synthetic tokenizer declarations and the locked PDF runtime.
    paths, runtime, make = make_native(tmp_path)
    native = ingestion_prepare.prepare(
        owned_scan.roots.originals, owned_scan.roots.derived, revision.revision_id,
        "pdf_extraction",
        Profile(
            runtime, make(paths[0], "bge_body"), make(paths[0], "bge_representation"),
            make(paths[1], "reranker_pair"), configured_runtime(), chunking.Policy(),
        ),
        end=end,
    )
    assert native == {
        "revision_id": revision.revision_id,
        "adapter": "pdf_extraction",
        "status": "no_native_chunks",
        "source_status": "partial_visual_needed",
        "coverage_kind": "pdf_pages",
        "counts": {"blocks": 0, "chunks": 0, "neighbors": 0, "receipts": 0},
    }

    generation = 1
    directory = tmp_path / "approved-roster"
    directory.mkdir(mode=0o700)
    path = directory / "roster.json"
    _write_private(path, scan_roster_bytes(pages, generation=generation, end=end))
    # The synthetic operator pins the published bytes once. Verification gets
    # that fixed pin independently of each proposed generation and page list.
    pin = sha256(path.read_bytes()).hexdigest()
    assert check_scan_roster(str(path), pin, pages, generation=generation, end=end) is True

    reviewed = []

    def authorize_review(page, cutoff):
        reviewed.append((page, cutoff))
        return page in pages and cutoff is end

    sources = dict(
        originals_root=owned_scan.roots.originals, derived_root=owned_scan.roots.derived,
        aggregate_read_cap=revision.source.size, end=end,
    )
    bindings = verify_scan_sources(pages, authorize_review=authorize_review, **sources)
    assert bindings == {revision.revision_id: owned_scan.revisions[revision.revision_id]}
    assert {page.manifest_id for page, _ in reviewed} == {page.manifest_id for page in pages}
    assert all(cutoff is end for _, cutoff in reviewed)
    owned_scan.revisions = bindings

    def follow(request_id):
        return _follow(
            owned_scan, owned_scan.citation["image_path"], request_id=request_id, end=end,
        )

    current = session.reader.read_selection()
    assert check_scan_roster(str(path), pin, pages, generation=generation + 1, end=end) is False
    assert check_scan_roster(
        str(path), pin, pages[::-1], generation=generation, end=end,
    ) is False
    assert session.reader.read_selection() == current

    def withdrawn_review(page, cutoff):
        return authorize_review(page, cutoff) and page == pages[0]

    with pytest.raises(ValueError) as refused:
        verify_scan_sources(pages, authorize_review=withdrawn_review, **sources)
    assert refused.value.__cause__ is refused.value.__context__ is None
    assert session.reader.read_selection() == current
    assert follow("synthetic-roster-current") == (200, _PNG)

    session.select(2, (session.narrow_scope,))
    assert check_scan_roster(str(path), pin, pages, generation=generation, end=end) is True
    assert verify_scan_sources(pages, authorize_review=authorize_review, **sources) == bindings
    status, body = follow("synthetic-roster-withdrawn")
    assert status == 404
    assert json.loads(body)["code"] == "source-unavailable" and _PNG not in body
