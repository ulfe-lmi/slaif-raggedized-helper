"""Optional offline rendering of selected pages from verified stored originals."""

from hashlib import sha256
import math
import re
from time import monotonic

from . import private_page_render_png, private_page_render_process
from .private_online_page_image import OriginalPageImageBinding
from .private_online_page_inventory import PageInventory, prepare_stored_page_inventory
from .private_policy_capture import _root_path_ok
from .provenance_records import catalog
from .schema import fingerprint
from .source_admission import OriginalStore

_HEX = re.compile(r"[0-9a-f]{64}")
_MAX_PDF_BYTES = 2_000_000
_MAX_PAGES = 32
_FAILURE = "private stored citation render unavailable"


def _check_end(end: float) -> None:
    if not monotonic() < end:
        raise ValueError


def _check_request(root: str, tool_sha256: str, runtime_sha256: str, end: float) -> None:
    if (
        not _root_path_ok(root)
        or type(tool_sha256) is not str
        or not _HEX.fullmatch(tool_sha256)
        or type(runtime_sha256) is not str
        or not _HEX.fullmatch(runtime_sha256)
        or type(end) is not float
        or not math.isfinite(end)
        or not 0.0 < end - monotonic() <= 30.0
    ):
        raise ValueError


def _check_page(revision_id: str, page: int) -> None:
    if (
        type(revision_id) is not str
        or len(revision_id) != 71
        or not revision_id.startswith("sha256:")
        or not _HEX.fullmatch(revision_id[7:])
        or type(page) is not int
        or not 1 <= page <= _MAX_PAGES
    ):
        raise ValueError


def _read_pdf(root: str, revision_id: str, end: float) -> tuple[str, bytes]:
    _check_end(end)
    store = OriginalStore._open_existing(root, end=end)
    with private_page_render_process._owned_cleanup(store.close):
        revision, pdf = store.read_verified(revision_id, max_bytes=_MAX_PDF_BYTES)
        _check_end(end)
        (scope,) = catalog((revision,))
        if (
            scope.revision_id != revision_id
            or revision.source.media_type != "application/pdf"
            or scope.redistribution_rights != "allowed"
        ):
            raise ValueError
    _check_end(end)
    return revision.blob, pdf


def _render_page(
    pdf: bytes,
    revision_id: str,
    original_sha256: str,
    page: int,
    *,
    tool_sha256: str,
    runtime_sha256: str,
    end: float,
    remaining_bytes: int | None = None,
) -> tuple[OriginalPageImageBinding, bytes]:
    _check_end(end)
    png = private_page_render_process.render_page_bytes(
        pdf, page, tool_sha256=tool_sha256, end=end,
    )
    _check_end(end)
    if remaining_bytes is not None and (type(png) is not bytes or len(png) > remaining_bytes):
        raise ValueError
    width, height = private_page_render_png.validate_rendered_png(png, end=end)
    _check_end(end)
    binding = OriginalPageImageBinding(
        source_revision=revision_id,
        original_sha256=original_sha256,
        page_number=page,
        width=width,
        height=height,
        renderer_fingerprint=fingerprint({
            "kind": "stored-citation-page-render",
            "version": 1,
            "tool": "poppler-pdftoppm",
            "tool_sha256": tool_sha256,
            "runtime_sha256": runtime_sha256,
            "dpi": 72,
            "page_mode": "single-full-page",
            "output": "png-rgb8-noninterlaced",
        }),
        png_sha256=sha256(png).hexdigest(),
    )
    _check_end(end)
    return binding, png


def render_stored_citation_page(
    root: str,
    revision_id: str,
    page: int,
    *,
    tool_sha256: str,
    runtime_sha256: str,
    end: float,
) -> tuple[OriginalPageImageBinding, bytes]:
    """Prepare a PNG and binding for an exact approved PDF revision and page.

    The operator independently verifies the approved runtime, including
    system libraries and fonts, and supplies its pin and the renderer pin.
    The fixed process verifies the renderer pin and renders at 72 DPI. The
    runtime pin records the operator's approval. The caller retains the
    original absolute deadline and remains responsible for authorization.
    """
    try:
        _check_page(revision_id, page)
        _check_request(root, tool_sha256, runtime_sha256, end)
        digest, pdf = _read_pdf(root, revision_id, end)
        return _render_page(
            pdf, revision_id, digest, page, tool_sha256=tool_sha256,
            runtime_sha256=runtime_sha256, end=end,
        )
    except Exception:
        pass
    raise ValueError(_FAILURE) from None


def prepare_rendered_page_inventory(
    root: str,
    pages: tuple[tuple[str, int], ...],
    *,
    max_pages: int,
    max_bytes: int,
    tool_sha256: str,
    runtime_sha256: str,
    end: float,
) -> PageInventory:
    """Render exact operator-approved pages and independently verify the inventory.

    One absolute end and both caps cover rendering and inventory preparation.
    The operator approves the source revisions, pages, renderer and runtime.
    The inventory confers no authority to release an image.
    """
    try:
        _check_request(root, tool_sha256, runtime_sha256, end)
        if (
            type(pages) is not tuple
            or not 1 <= len(pages) <= _MAX_PAGES
            or type(max_pages) is not int
            or not len(pages) <= max_pages
            or type(max_bytes) is not int
            or max_bytes <= 0
        ):
            raise ValueError

        groups: dict[str, list[int]] = {}
        seen: set[tuple[str, int]] = set()
        for pair in pages:
            _check_end(end)
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError
            revision_id, page = pair
            _check_page(revision_id, page)
            if pair in seen:
                raise ValueError
            seen.add(pair)
            groups.setdefault(revision_id, []).append(page)

        rendered: dict[tuple[str, int], tuple[OriginalPageImageBinding, bytes]] = {}
        remaining = max_bytes
        for revision_id, numbers in groups.items():
            if remaining == 0:
                raise ValueError
            digest, pdf = _read_pdf(root, revision_id, end)
            for page in numbers:
                if remaining == 0:
                    raise ValueError
                binding, png = _render_page(
                    pdf, revision_id, digest, page, tool_sha256=tool_sha256,
                    runtime_sha256=runtime_sha256, end=end, remaining_bytes=remaining,
                )
                remaining -= len(png)
                rendered[(revision_id, page)] = binding, png
            del pdf

        pairs = tuple(rendered[pair] for pair in pages)
        _check_end(end)
        inventory = prepare_stored_page_inventory(
            root, pairs, max_pages=max_pages, max_bytes=max_bytes, end=end,
        )
        _check_end(end)
        return inventory
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
