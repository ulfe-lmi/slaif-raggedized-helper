"""Reconstruct an independently approved visual selection without inference."""

import json
from collections.abc import Callable
from dataclasses import dataclass, replace
from hashlib import sha256

from . import private_evaluate_input_file as checked_file
from .config import ServingStoreRootsConfig
from .context_command_input import _check_end
from .private_online_page_inventory import PageInventory
from .private_online_revision_binding import _valid_aggregate_read_cap
from .private_online_serving_plan import _valid_pin
from .private_page_observation_record import _DIGEST, PageWork, _checked_model, page_work_key
from .private_page_render import _MAX_PAGES, _check_page, prepare_rendered_page_inventory
from .private_page_transcription_request import _LAYOUT_FORMAT, _LITERAL_FORMAT
from .private_page_visual_blocks import _check_revision
from .private_scan_roster import _MAX_BYTES, check_scan_roster
from .private_scan_selection import ScanSelection, prepare_scan_selection
from .private_visual_lookup import ReviewedPage
from .schema import ModelIdentity
from .source_evidence import _json

_FAILURE = "private scan restart refused"


@dataclass(frozen=True, slots=True, repr=False)
class ScanRosterRow:
    revision_id: str
    scope_fingerprint: str
    page_number: int
    image_id: str
    manifest_id: str
    work_key: str


@dataclass(frozen=True, slots=True, repr=False)
class ApprovedScanProducer:
    model: ModelIdentity
    backend_fingerprint: str
    projector_fingerprint: str
    producer_fingerprint: str
    observation_format: str = _LITERAL_FORMAT


def _read_roster(selection: ScanSelection, end: float) -> bytes:
    raw = checked_file._read_checked(
        selection.path, end, _MAX_BYTES, checked_file.InputFileError,
    )
    if sha256(raw).hexdigest() != selection.expected_sha256:
        raise ValueError
    return raw


def _parse_rows(raw: bytes, generation: int, max_pages: int) -> tuple[ScanRosterRow, ...]:
    data = json.loads(raw)
    if (
        type(data) is not dict or data.keys() != {"kind", "generation", "pages"}
        or data["kind"] != "reviewed-scan-roster-v1"
        or type(data["generation"]) is not int or data["generation"] != generation
        or type(data["pages"]) is not list or not 1 <= len(data["pages"]) <= max_pages
        or _json(data) != raw
    ):
        raise ValueError
    rows = tuple(ScanRosterRow(**fields) for fields in data["pages"])
    for row in rows:
        _check_page(row.revision_id, row.page_number)
        if (
            not _valid_pin(row.image_id) or not _valid_pin(row.manifest_id)
            or any(type(pin) is not str or not _DIGEST.fullmatch(pin)
                   for pin in (row.scope_fingerprint, row.work_key))
        ):
            raise ValueError
    if (
        len({(row.revision_id, row.page_number) for row in rows}) != len(rows)
        or len({row.image_id for row in rows}) != len(rows)
    ):
        raise ValueError
    return rows


def _capture_producer(producer: ApprovedScanProducer) -> ApprovedScanProducer:
    if type(producer) is not ApprovedScanProducer or any(
        type(pin) is not str or not _DIGEST.fullmatch(pin)
        for pin in (producer.backend_fingerprint, producer.projector_fingerprint,
                    producer.producer_fingerprint)
    ):
        raise ValueError
    if (type(producer.observation_format) is not str
            or producer.observation_format not in (_LITERAL_FORMAT, _LAYOUT_FORMAT)):
        raise ValueError
    return replace(producer, model=_checked_model(producer.model))


def _recover_page(row: ScanRosterRow, producer: ApprovedScanProducer, inventory: PageInventory):
    record = inventory.lookup(row.image_id)
    if record is None:
        raise ValueError
    binding = record.binding
    if (
        binding.source_revision != row.revision_id or binding.page_number != row.page_number
        or binding.image_ref.image_id != row.image_id
    ):
        raise ValueError
    work = PageWork(
        binding, producer.model, producer.backend_fingerprint, producer.projector_fingerprint,
        producer.producer_fingerprint, row.scope_fingerprint,
        observation_format=producer.observation_format,
    )
    _check_revision(record.revision, work)
    if page_work_key(work) != row.work_key:
        raise ValueError
    return ReviewedPage(row.manifest_id, work, record.revision)


def prepare_restarted_scan_selection(
    selection: ScanSelection,
    *,
    store_roots: ServingStoreRootsConfig,
    resolve_approved_work: Callable[[ScanRosterRow, float], ApprovedScanProducer],
    tool_sha256: str,
    runtime_sha256: str,
    max_pages: int,
    max_bytes: int,
    aggregate_read_cap: int,
    byte_ceiling: int,
    body_cap_bytes: int,
    end: float,
) -> tuple[tuple[ReviewedPage, ...], PageInventory]:
    """Recover exact launch inputs under separate producer and evidence approvals.

    The supervisor owns the independent roster pin, qualified renderer and
    runtime, store roots, and current review decisions. The resolver approves
    rerender and selects the observation format for each exact row. Selection review still
    governs use of retained evidence. Both callbacks share the original end.
    The aggregate read cap covers final verification of distinct originals.
    max_bytes bounds the rendered inventory. The renderer applies its own
    limits to original PDF input.
    """
    try:
        _check_end(end)
        if (
            type(selection) is not ScanSelection or type(store_roots) is not ServingStoreRootsConfig
            or not callable(selection.authorize_review) or not callable(resolve_approved_work)
            or type(selection.generation) is not int or not 1 <= selection.generation <= 2**53 - 1
            or not all(_valid_pin(pin) for pin in (
                selection.expected_sha256, tool_sha256, runtime_sha256,
            ))
            or type(max_pages) is not int or max_pages < 1
            or any(type(cap) is not int or cap < 1 for cap in (
                max_bytes, byte_ceiling, body_cap_bytes,
            ))
            or not _valid_aggregate_read_cap(aggregate_read_cap) or aggregate_read_cap == 0
        ):
            raise ValueError
        expected = replace(selection)
        roots = ServingStoreRootsConfig.model_validate(vars(store_roots).copy(), strict=True)
        raw = _read_roster(expected, end)
        rows = _parse_rows(raw, expected.generation, min(max_pages, _MAX_PAGES))

        def check_current():
            _check_end(end)
            if (
                selection.path is not expected.path
                or selection.generation is not expected.generation
                or selection.expected_sha256 is not expected.expected_sha256
                or selection.authorize_review is not expected.authorize_review
                or vars(store_roots) != vars(roots)
                or _read_roster(expected, end) != raw
            ):
                raise ValueError

        producers = []
        check_current()
        for row in rows:
            supplied = replace(row)
            producer = _capture_producer(resolve_approved_work(supplied, end))
            check_current()
            if supplied != row:
                raise ValueError
            producers.append(producer)

        inventory = prepare_rendered_page_inventory(
            roots.originals, tuple((row.revision_id, row.page_number) for row in rows),
            max_pages=max_pages, max_bytes=max_bytes, tool_sha256=tool_sha256,
            runtime_sha256=runtime_sha256, end=end,
        )
        check_current()
        if type(inventory) is not PageInventory:
            raise ValueError
        pages = tuple(
            _recover_page(row, producer, inventory)
            for row, producer in zip(rows, producers, strict=True)
        )

        def authorize_review(page, cutoff):
            check_current()
            if cutoff is not end or expected.authorize_review(page, cutoff) is not True:
                return False
            check_current()
            return True

        prepare_scan_selection(
            replace(expected, authorize_review=authorize_review), pages, inventory=inventory,
            store_roots=roots, aggregate_read_cap=aggregate_read_cap, byte_ceiling=byte_ceiling,
            body_cap_bytes=body_cap_bytes, end=end,
        )
        check_current()
        if check_scan_roster(expected.path, expected.expected_sha256, pages,
                             generation=expected.generation, end=end):
            return pages, inventory
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
