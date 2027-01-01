"""Restart from independently approved synthetic scan inputs and retained stores."""

from contextlib import closing
from dataclasses import asdict, replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic

import pytest

from slaif_raggedized_helper import private_page_render as render
from slaif_raggedized_helper.config import ServingStoreRootsConfig
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_page_layout import PageLayout, PageTable, encode_page_layout
from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
from slaif_raggedized_helper.private_page_observation_store import (
    publish_observation,
    read_observation,
)
from slaif_raggedized_helper.private_page_transcription import PageObservation
from slaif_raggedized_helper.private_page_transcription_output import PageTranscription
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.private_scan_roster import scan_roster_bytes
from slaif_raggedized_helper.private_scan_selection import ScanSelection, prepare_scan_selection
from slaif_raggedized_helper.private_visual_lookup import ReviewedPage
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import Capability, ModelIdentity, fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore, Source
from test_private_citation_source import _write_private
from test_private_scan_lookup_journey import _scan_pdf, _scope_fingerprint
from test_private_stored_citation_render import _PNG, _RUNTIME, _TOOL

_ORDER = (2, 1)
_LINES = {1: ("Pretok črpalke 37 L/min",), 2: ("Pressure [unreadable]", "Common plate")}
_LAYOUT = PageLayout(
    ("Pretok / Flow (L/min)", "Station", "Rate", "North", "37", "PUMP", "A", "[unreadable]"),
    True, (PageTable(1, (2, 3), ((4, 5),)),), ((6, 7),),
)
_MODEL = ModelIdentity(
    name="synthetic", adapter="gateway-responses",
    declared_capabilities=frozenset({Capability.TEXT, Capability.VISION, Capability.JSON_MODE}),
)
_PINS = {
    "backend_fingerprint": fingerprint("synthetic backend"),
    "projector_fingerprint": fingerprint("synthetic projector"),
    "producer_fingerprint": fingerprint("synthetic producer"),
}


def _no_dispatch(*args, **kwargs):
    pytest.fail("the offline restart test reached Gateway dispatch")


def _synthetic_render(calls):
    def process(pdf, page, *, tool_sha256, end):
        assert pdf == _scan_pdf() and page in _ORDER
        assert tool_sha256 == _TOOL and monotonic() < end
        calls.append((page, end))
        return _PNG

    return process


def _identity(page):
    binding = page.work.binding
    return dict(
        revision_id=page.revision.revision_id, scope_fingerprint=page.work.scope_fingerprint,
        page_number=binding.page_number, image_id=binding.image_ref.image_id,
        manifest_id=page.manifest_id, work_key=page_work_key(page.work),
    )


def _limits():
    return dict(aggregate_read_cap=4096, byte_ceiling=16384, body_cap_bytes=16384)


@pytest.fixture
def restart_inputs(tmp_path, monkeypatch):
    return _prepare_restart_inputs(tmp_path, monkeypatch, mixed=False)


@pytest.fixture
def mixed_restart_inputs(tmp_path, monkeypatch):
    return _prepare_restart_inputs(tmp_path, monkeypatch, mixed=True)


def _prepare_restart_inputs(tmp_path, monkeypatch, *, mixed):
    approved, originals, derived, snapshots = (
        tmp_path / name for name in ("approved", "originals", "derived", "snapshots")
    )
    for directory in (approved, originals, derived, snapshots):
        directory.mkdir(mode=0o700)
    roots = ServingStoreRootsConfig(
        originals=str(originals), derived=str(derived), snapshots=str(snapshots),
    )
    pdf = _scan_pdf()
    (approved / "scan.pdf").write_bytes(pdf)
    source = Source(
        logical_id="synthetic-restart", relative_path="scan.pdf", display_uri="scan.pdf",
        corpus="scans", version="1", access_labels=("staff",), processing_approved=True,
        redistribution_rights="allowed", media_type="application/pdf", size=len(pdf),
        sha256=sha256(pdf).hexdigest(),
    )
    with closing(OriginalStore(originals)) as store:
        revision = store.admit(approved, source)
    scope, = catalog((revision,))
    end = monotonic() + 15.0
    calls = []
    monkeypatch.setattr(
        render.private_page_render_process, "render_page_bytes", _synthetic_render(calls),
    )
    inventory = render.prepare_rendered_page_inventory(
        roots.originals, tuple((revision.revision_id, number) for number in _ORDER),
        max_pages=2, max_bytes=2 * len(_PNG), tool_sha256=_TOOL, runtime_sha256=_RUNTIME, end=end,
    )
    assert calls == [(number, end) for number in _ORDER]

    pages = []
    with closing(Store(derived)) as store:
        for record in inventory._pages.values():
            number = record.binding.page_number
            layout = mixed and number == 2
            work = PageWork(
                binding=record.binding, model=_MODEL, scope_fingerprint=_scope_fingerprint(scope),
                observation_format="layout-v1" if layout else "literal-v1", **_PINS,
            )
            transcription_request = build_page_transcription_request(
                work.binding, model=_MODEL, request_id=f"scan-{number}",
                max_output_tokens=32, deadline_seconds=1.0,
                observation_format=work.observation_format,
            )
            transcription = _LAYOUT if layout else PageTranscription(_LINES[number], number == 2)
            observation = PageObservation(
                work.binding, transcription_request.request_id, transcription,
                work.backend_fingerprint, _MODEL, work.projector_fingerprint,
                fingerprint(transcription_request.items[0].text), None,
            )
            manifest = publish_observation(store, work, observation)
            pages.append(ReviewedPage(manifest, work, revision))
    pages = tuple(sorted(pages, key=lambda page: -page.work.binding.page_number))
    roster = tmp_path / "roster.json"
    raw = scan_roster_bytes(pages, generation=1, end=end)
    digest = sha256(raw).hexdigest()
    _write_private(roster, raw)
    selection = ScanSelection(
        path=str(roster), expected_sha256=digest, generation=1,
        authorize_review=lambda page, cutoff: page in pages and cutoff is end,
    )
    assert set(prepare_scan_selection(
        selection, pages, inventory=inventory, store_roots=roots, end=end, **_limits(),
    )) == {revision.revision_id}
    return dict(
        roots=roots.model_dump(), roster=str(roster), pin=digest,
        approvals=[_identity(page) for page in pages],
        formats={page_work_key(page.work): page.work.observation_format for page in pages},
    )


def _retained_bytes(inputs):
    roots = (Path(inputs["roots"][name]) for name in ("originals", "derived", "snapshots"))
    return {path: path.read_bytes() for root in roots for path in root.rglob("*") if path.is_file()}


def test_restarts_reviewed_scan_from_stores(restart_inputs):
    _assert_restart_from_stores(restart_inputs)


def test_restarts_mixed_reviewed_scan_from_stores(mixed_restart_inputs):
    _assert_restart_from_stores(mixed_restart_inputs)


def _assert_restart_from_stores(restart_inputs):
    formats = restart_inputs["formats"]
    ordered_formats = [formats[row["work_key"]] for row in restart_inputs["approvals"]]
    mixed = "layout-v1" in ordered_formats
    before = _retained_bytes(restart_inputs)
    roster = Path(restart_inputs["roster"]).read_bytes()
    result = subprocess.run(
        [sys.executable, "-B", __file__], input=json.dumps(restart_inputs), text=True,
        capture_output=True, timeout=30, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {
        "pages": restart_inputs["approvals"],
        "lines": [list(_LAYOUT.lines if mixed and number == 2 else _LINES[number])
                  for number in _ORDER],
        "formats": ordered_formats,
        "layouts": [json.loads(encode_page_layout(_LAYOUT)) if mixed else None, None],
        "png_sha256": [sha256(_PNG).hexdigest()] * 2,
        "review_withdrawn": True,
    }
    assert _retained_bytes(restart_inputs) == before
    assert Path(restart_inputs["roster"]).read_bytes() == roster


def _restart_child(inputs):
    from slaif_raggedized_helper.private_scan_restart import (
        ApprovedScanProducer,
        prepare_restarted_scan_selection,
        ScanRosterRow,
    )

    roots = ServingStoreRootsConfig(**inputs["roots"])
    approved = inputs["approvals"]
    denied = []
    recovered_rows = []
    withdrawn = False
    wrong_format = False
    end = monotonic() + 15.0

    def resolve(row, cutoff):
        assert type(row) is ScanRosterRow and cutoff is end
        identity = asdict(row)
        if identity not in approved:
            raise ValueError("synthetic producer approval refused")
        recovered_rows.append(identity)
        producer = ApprovedScanProducer(model=_MODEL, **_PINS)
        if not wrong_format and inputs["formats"][row.work_key] == "layout-v1":
            producer = replace(producer, observation_format="layout-v1")
        return producer

    def review(page, cutoff):
        assert cutoff is end
        identity = _identity(page)
        if withdrawn and identity == approved[0]:
            denied.append(identity)
            return False
        return identity in approved

    selection = ScanSelection(
        path=inputs["roster"], expected_sha256=inputs["pin"], generation=1, authorize_review=review,
    )
    options = dict(
        store_roots=roots, resolve_approved_work=resolve,
        tool_sha256=_TOOL, runtime_sha256=_RUNTIME,
        max_pages=2, max_bytes=2 * len(_PNG), end=end, **_limits(),
    )
    calls = []
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            render.private_page_render_process, "render_page_bytes", _synthetic_render(calls),
        )
        patch.setattr(GatewayGenerator, "generate", _no_dispatch)
        patch.setattr(GatewayGenerator, "generate_guarded", _no_dispatch)
        patch.setattr(GatewayTransport, "post_json", _no_dispatch)
        pages, inventory = prepare_restarted_scan_selection(selection, **options)
        assert tuple(_identity(page) for page in pages) == tuple(approved)
        assert all(identity in recovered_rows for identity in approved)
        assert calls == [(number, end) for number in _ORDER]
        lines, image_digests, layouts = [], [], []
        for page in pages:
            record = inventory.lookup(page.work.binding.image_ref.image_id)
            assert record.binding == page.work.binding and record.revision == page.revision
            assert record.png == _PNG
            image_digests.append(sha256(record.png).hexdigest())
            _, blocks = read_reviewed_page_blocks(
                roots.derived, page.manifest_id, page.work, revision=page.revision,
                authorize=lambda work, cutoff: work == page.work and review(page, cutoff), end=end,
            )
            lines.append([block.text for block in blocks])
            if page.work.observation_format == "layout-v1":
                observation = read_observation(
                    roots.derived, page.manifest_id, page.work,
                    authorize=lambda work, cutoff: work == page.work and review(page, cutoff),
                    end=end,
                )
                assert observation.transcription == _LAYOUT
                layouts.append(json.loads(encode_page_layout(observation.transcription)))
            else:
                layouts.append(None)

        withdrawn = True
        with pytest.raises(ValueError) as caught:
            prepare_restarted_scan_selection(selection, **options)
        assert type(caught.value) is ValueError
        assert caught.value.__cause__ is caught.value.__context__ is None
        assert denied and all(identity == approved[0] for identity in denied)
        if "layout-v1" in inputs["formats"].values():
            withdrawn = False
            wrong_format = True
            with pytest.raises(ValueError, match="^private scan restart refused$"):
                prepare_restarted_scan_selection(selection, **options)
    return dict(
        pages=[_identity(page) for page in pages], lines=lines, layouts=layouts,
        formats=[page.work.observation_format for page in pages],
        png_sha256=image_digests, review_withdrawn=bool(denied),
    )


if __name__ == "__main__":
    print(json.dumps(_restart_child(json.load(sys.stdin))))
