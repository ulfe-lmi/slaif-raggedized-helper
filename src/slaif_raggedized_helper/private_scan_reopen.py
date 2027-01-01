"""Private supervised follow of one retained scan citation."""

from collections.abc import Callable
from copy import deepcopy
from math import isfinite
from time import monotonic

from .private_layout_choices import encode_choices
from .private_online_page_image import _MAX_PNG_BYTES, OriginalPageImageBinding, _matches_page_png
from .private_online_page_inventory import PageInventory
from .private_online_page_original import recheck_original_page
from .private_online_page_read import OriginalPageReadRecord
from .private_page_transcription import PageChoice, PageQuote
from .private_page_transcription_request import _LAYOUT_FORMAT
from .private_page_visual_blocks import (
    _check_revision,
    read_reviewed_page_blocks,
    read_reviewed_page_projection,
)
from .private_policy_capture import PolicyCaptureReader, _root_path_ok
from .private_policy_request import _MAX_DEADLINE_MS
from .private_scan_answer import ScanLineAnswer
from .private_scan_citation import ScanLayoutAnswer
from .private_source_read import SourceReadAuthorization, _authorize_source_read_fixed_end
from .private_visual_lookup import ReviewedPage, VisualHit, _page_identity, _pin_reviewed_pages
from .provenance_records import Block, Restrictions
from .raw_lexical_search import _authority
from .source_admission import OriginalStore
from .source_evidence import _json

_FAILURE = "private scan citation reopen refused"


def reopen_scan_citation(
    root: str,
    answer: ScanLineAnswer,
    page: ReviewedPage,
    *,
    reader: PolicyCaptureReader,
    supplied_bytes: bytes,
    restrictions: Restrictions | None = None,
    authorize: Callable[[ReviewedPage, float], bool],
    inventory: PageInventory,
    originals: OriginalStore,
    request_id: str,
    byte_ceiling: int,
    image_ceiling: int,
    end: float,
) -> bytes:
    """Stage a private citation after fresh source and independent review checks.

    The trusted caller owns the server-held answer, approved inventory, and
    lifetime of the borrowed original store. The cooperative review callback
    checks current fidelity approval for the exact manifest, work key and
    citation purpose under the supplied cutoff. The prior answer or image link
    carries no current authority. No image bytes leave this operation.
    """
    try:
        return _reopen_citations(
            root, answer, page, reader=reader, supplied_bytes=supplied_bytes,
            restrictions=restrictions, authorize=authorize, inventory=inventory,
            originals=originals, request_id=request_id, byte_ceiling=byte_ceiling,
            image_ceiling=image_ceiling, end=end, layout_answer=False,
        )
    finally:
        supplied_bytes = None


def reopen_layout_citations(
    root: str,
    answer: ScanLayoutAnswer,
    page: ReviewedPage,
    *,
    reader: PolicyCaptureReader,
    supplied_bytes: bytes,
    restrictions: Restrictions | None = None,
    authorize: Callable[[ReviewedPage, float], bool],
    inventory: PageInventory,
    originals: OriginalStore,
    request_id: str,
    byte_ceiling: int,
    image_ceiling: int,
    end: float,
) -> tuple[bytes, ...]:
    """Stage ordered literal support after a fresh supervised layout reopen."""
    try:
        return _reopen_citations(
            root, answer, page, reader=reader, supplied_bytes=supplied_bytes,
            restrictions=restrictions, authorize=authorize, inventory=inventory,
            originals=originals, request_id=request_id, byte_ceiling=byte_ceiling,
            image_ceiling=image_ceiling, end=end, layout_answer=True,
        )
    finally:
        supplied_bytes = None


def _reopen_citations(
    root: str,
    answer: ScanLineAnswer | ScanLayoutAnswer,
    page: ReviewedPage,
    *,
    reader: PolicyCaptureReader,
    supplied_bytes: bytes,
    restrictions: Restrictions | None = None,
    authorize: Callable[[ReviewedPage, float], bool],
    inventory: PageInventory,
    originals: OriginalStore,
    request_id: str,
    byte_ceiling: int,
    image_ceiling: int,
    end: float,
    layout_answer: bool,
) -> bytes | tuple[bytes, ...]:
    try:
        try:
            if (
                type(end) is not float or not isfinite(end) or not 0 < end - monotonic() <= 30
                or not _root_path_ok(root)
                or type(answer) is not (ScanLayoutAnswer if layout_answer else ScanLineAnswer)
                or type(answer.hit) is not VisualHit
                or type(answer.observation) is not (PageChoice if layout_answer else PageQuote)
                or (not layout_answer and type(answer.block) is not Block)
                or type(answer.hit.blocks) is not tuple or not 1 <= len(answer.hit.blocks) <= 256
                or type(inventory) is not PageInventory or type(originals) is not OriginalStore
                or type(request_id) is not str or not 1 <= len(request_id) <= 128
                or request_id != answer.observation.request_id
                or type(byte_ceiling) is not int or byte_ceiling <= 0
                or type(image_ceiling) is not int or image_ceiling < 33
                or not callable(authorize)
            ):
                raise ValueError
            if layout_answer:
                choice = answer.choice
                observation = answer.observation
                selected = observation.choice
                encode_choices((choice,))
                if type(selected) is not int or not 1 <= selected <= 64:
                    raise ValueError
                kind, positions, lines = choice.kind, choice.positions, choice.lines
            identity = _page_identity(page)
            if layout_answer and page.work.observation_format != _LAYOUT_FORMAT:
                raise ValueError
            scope, manifest_id, work_key = identity
            _check_revision(page.revision, page.work)
            binding = page.work.binding
            image_ref = binding.image_ref
            hit = answer.hit
            if (
                hit.scope != scope or hit.manifest_id != manifest_id or hit.work_key != work_key
                or hit.revision_id != scope.revision_id or hit.page_number != binding.page_number
                or hit.image_id != image_ref.image_id or answer.observation.binding != binding
            ):
                raise ValueError
            scope_bytes = _json(scope.model_dump(mode="json"))
            _, restrictions_snapshot = _authority(None, restrictions)
            answer_snapshot = deepcopy(answer)
            page_snapshot = deepcopy(page)
            callback_page = deepcopy(page_snapshot)
            pages_unchanged = _pin_reviewed_pages((page, callback_page)) if layout_answer else None
            image_index = inventory._pages
            source_read = _authorize_source_read_fixed_end(
                reader, supplied_bytes, end=end, document=scope.document_id,
                revision=scope.revision_id, scope_bytes=scope_bytes,
                restrictions=restrictions_snapshot,
            )
        finally:
            supplied_bytes = None

        if (
            type(source_read) is not SourceReadAuthorization
            or source_read._reader is not reader or source_read._end != end
        ):
            raise ValueError

        record = record_snapshot = None

        def stable(cutoff: float) -> bool:
            return (
                monotonic() < cutoff <= end and inventory._pages is image_index
                and not getattr(originals, "_closed", False)
                and answer == answer_snapshot and record == record_snapshot
                and (
                    not layout_answer
                    or (pages_unchanged() and answer.observation is observation
                        and answer.choice is choice and choice.kind is kind
                        and choice.positions is positions
                        and choice.lines is lines
                        and type(answer.observation.choice) is int
                        and answer.observation.choice == selected)
                )
                and _page_identity(page) == identity and _page_identity(callback_page) == identity
                and _authority(None, restrictions)[1] == restrictions_snapshot
                and monotonic() < cutoff
            )

        def current(cutoff: float) -> bool:
            if type(cutoff) is not float or not isfinite(cutoff) or not stable(cutoff):
                return False
            remaining = int((cutoff - monotonic()) * 1000)
            return (
                remaining >= 1
                and source_read.recheck(deadline_ms=min(remaining, _MAX_DEADLINE_MS)) is True
                and stable(cutoff)
            )

        def approved(cutoff: float) -> bool:
            if not current(cutoff):
                return False
            allowed = authorize(callback_page, cutoff) is True
            return current(cutoff) and allowed

        if not approved(end):
            raise ValueError
        record = inventory.lookup(image_ref.image_id)
        if (
            type(record) is not OriginalPageReadRecord
            or type(record.binding) is not OriginalPageImageBinding
            or record.binding != page_snapshot.work.binding
            or record.revision != page_snapshot.revision
            or record.document_id != scope.document_id or record.scope_bytes != scope_bytes
            or type(record.png) is not bytes
            or not 33 <= len(record.png) <= min(image_ceiling, _MAX_PNG_BYTES)
            or not _matches_page_png(record.png, record.binding)
        ):
            raise ValueError
        record_snapshot = deepcopy(record)
        if not stable(end) or recheck_original_page(
            originals, source_read, revision=page_snapshot.revision,
            document_id=scope.document_id, scope_bytes=scope_bytes,
            binding=page_snapshot.work.binding, image_ref=image_ref,
        ) is not True:
            raise ValueError

        def authorize_manifest(work, cutoff):
            return work is page_snapshot.work and cutoff == end and approved(cutoff)

        if layout_answer:
            from .private_scan_citation import stage_layout_citations

            _, blocks, layout = read_reviewed_page_projection(
                root, manifest_id, page_snapshot.work, revision=page_snapshot.revision,
                authorize=authorize_manifest, end=end,
            )
            if not stable(end):
                raise ValueError
            staged_support = stage_layout_citations(
                answer_snapshot, page_snapshot, request_id=request_id,
                blocks=blocks, layout=layout, byte_ceiling=byte_ceiling,
            )
            if (
                type(staged_support) is tuple and len(staged_support) == len(positions)
                and all(type(raw) is bytes and 0 < len(raw) <= 8192 for raw in staged_support)
                and sum(map(len, staged_support)) <= min(65536, byte_ceiling)
                and approved(end)
            ):
                return staged_support
            raise ValueError

        _, blocks = read_reviewed_page_blocks(
            root, manifest_id, page_snapshot.work, revision=page_snapshot.revision,
            authorize=authorize_manifest, end=end,
        )
        if not stable(end):
            raise ValueError

        from .private_scan_citation import stage_scan_citation

        staged = stage_scan_citation(
            answer_snapshot, page_snapshot, request_id=request_id,
            blocks=blocks, byte_ceiling=byte_ceiling,
        )
        if type(staged) is bytes and 0 < len(staged) <= byte_ceiling and approved(end):
            return staged
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
